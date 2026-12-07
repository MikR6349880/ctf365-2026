#!/usr/bin/env python3
"""Разбор $MFT (NTFS) напрямую, чтобы корректно искать подтасовку времени.

Зачем это нужно: fls/istat дают либо текущее состояние, либо по одной записи за раз,
а USN-журнал ссылается на пару (индекс, sequence). Собственный разбор $MFT решает
обе проблемы: у каждой записи есть её sequence, $STANDARD_INFORMATION и все $FILE_NAME,
и сравнение $SI с $FN происходит внутри ОДНОЙ записи, а не между разными жизнями.

Признаки подтасовки, которые мы ищем (в порядке достоверности):
  A. $SI Created/Modified сильно отличаются от $FN Created той же записи —
     время «подкрашено» приложением, ядро помнит момент создания записи;
  B. $SI Modified раньше $SI Created — невозможное сочетание, классический
     след неаккуратного stomping;
  C. $FN содержит два имени, которые не соответствуют друг другу по 8.3-правилу —
     признак переименования (отвечает на «original name»).

Использование:
    parse_mft.py <дампы $MFT> [--users-only] [--min-diff-days N]
"""
import struct
import sys
from datetime import datetime, timedelta

FILETIME_BASE = datetime(1601, 1, 1)


def ft(raw: int):
    """FILETIME -> datetime в UTC; 0 и мусор -> None."""
    if raw is None or raw <= 0 or raw > (1 << 63):
        return None
    try:
        return FILETIME_BASE + timedelta(microseconds=raw // 10)
    except OverflowError:
        return None


def epoch(dt):
    return None if dt is None else int((dt - datetime(1970, 1, 1)).total_seconds())


def walk(data):
    """Итератор записей MFT. Размер записи определяем по сигнатуре, а не берём «1024» на веру."""
    size = None
    for cand in (512, 1024, 2048, 4096):
        if data[cand:cand + 4] == b"FILE":
            size = cand
            break
    if size is None:
        raise SystemExit("не удалось определить размер записи MFT по сигнатуре FILE")
    print(f"# размер записи MFT определён как {size} байт", file=sys.stderr)

    for off in range(0, len(data) - size + 1, size):
        rec = data[off:off + size]
        if rec[:4] != b"FILE":
            continue
        # Заголовок записи MFT: 0x00 "FILE", 0x04 fixup offset, 0x06 fixup count,
        # 0x08 LSN, 0x10 USN sequence, 0x12 link count, 0x14 offset атрибутов,
        # 0x16 флаги, 0x18 used size, 0x1A allocated size, 0x1C file reference.
        seq = struct.unpack_from("<H", rec, 0x10)[0]
        attrs_off = struct.unpack_from("<H", rec, 0x14)[0]
        flags = struct.unpack_from("<H", rec, 0x16)[0]
        idx = off // size
        if not (flags & 0x01):          # запись не занята
            continue
        pos = attrs_off
        si = None
        fn = []
        while pos + 4 <= size:
            atype = struct.unpack_from("<I", rec, pos)[0]
            if atype == 0xFFFFFFFF:
                break
            alen = struct.unpack_from("<I", rec, pos + 4)[0]
            if alen < 8 or pos + alen > size:
                break
            non_res = rec[pos + 8]
            if atype == 16 and non_res == 0 and alen >= 96:
                # тело $STANDARD_INFORMATION начинается со смещения 24 заголовка:
                # created, modified, mft_modified, accessed
                c, m, _mm, a = struct.unpack_from("<QQQQ", rec, pos + 24)
                si = (ft(c), ft(m), ft(a))
            elif atype == 48 and non_res == 0 and alen >= 90:
                # тело $FILE_NAME: parent(8), modified, accessed, created, mft_modified
                # (по 8), flags(4), ea(4), name_len(2), name_off(2) — всё от pos+24
                parent = struct.unpack_from("<Q", rec, pos + 24)[0]
                fm, _fa, fc, _fmft = struct.unpack_from("<QQQQ", rec, pos + 32)
                nlen, noff = struct.unpack_from("<HH", rec, pos + 72)
                name = rec[pos + 24 + noff: pos + 24 + noff + nlen].decode("utf-16-le", "replace")
                fn.append((name, parent & 0xFFFFFFFF, ft(fc), ft(fm)))
            pos += alen
        if si and fn:
            yield idx, seq, flags, si, fn


def main() -> int:
    path = sys.argv[1]
    min_days = 1
    users_only = "--users-only" in sys.argv
    if "--min-diff-days" in sys.argv:
        min_days = int(sys.argv[sys.argv.index("--min-diff-days") + 1])
    thresh = min_days * 86400

    data = open(path, "rb").read()

    hits = 0
    for idx, seq, flags, (si_c, si_m, _si_a), fn in walk(data):
        long_names = [x for x in fn if not (len(x[0]) == 13 and x[0][8] == "~" and x[0][11] == ".")]
        base = long_names[0] if long_names else fn[0]
        name, parent, fn_c, fn_m = base
        full = f"{idx}-{seq}:{name}"
        if users_only and "/Users/" not in name and "\\Users\\" not in name:
            continue
        reasons = []
        if si_c and fn_c and abs(epoch(si_c) - epoch(fn_c)) > thresh:
            reasons.append("CREATED")
        if si_m and fn_m and abs(epoch(si_m) - epoch(fn_m)) > thresh:
            reasons.append("MODIFIED")
        if si_c and si_m and epoch(si_m) < epoch(si_c):
            reasons.append("SI_MTIME<SI_CTIME")
        # 8.3-имя не соответствует длинному — признак переименования
        short = [x for x in fn if x is not base and len(x[0]) == 13 and x[0][8] == "~"]
        if reasons or short:
            tag = ",".join(reasons) if reasons else "SHORTNAME"
            print(f"{tag:<22} si_c={si_c} si_m={si_m} fn_c={fn_c} mft={idx}/{seq} name={name!r}")
            hits += 1
            if hits >= 120:
                break

    print(f"# показано кандидатов: {hits}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
