#!/usr/bin/env python3
"""Разбор $UsnJrnl:$J (NTFS) по дампу, полученному через icat.

Зачем: атрибуты времени ($SI/$FN) можно привести к «легендарной» дате, и по ним
подтасовка не всегда видна. USN-журнал — это журнал событий тома: он хранит записи
о переименованиях и об изменении базовой информации, включая фактическое время
операции. Именно там обычно и находится ответ на вопрос «какой файл был time-stomped»
и «как он назывался раньше».

Использование:
    parse_usn.py <файл с дампом $J> <файл листинга fls -m> [окно_начало_epoch] [окно_конец_epoch]

Окно задаётся в Unix-epoch по UTC; если не задано — выводятся все Rename/BasicInfo.
"""
import struct
import sys
from datetime import datetime, timedelta

EPOCH_DIFF = timedelta(microseconds=10)  # FILETIME: 100-нс тики с 1601-01-01
FILETIME_EPOCH_START = datetime(1601, 1, 1)

REASONS = {
    0x00000001: "BasicInfoChange",
    0x00000002: "ConfigurationChange",
    0x00000004: "DataExtend",
    0x00000008: "DataOverwrite",
    0x00000010: "DataTruncate",
    0x00000020: "FileCreate",
    0x00000040: "FileDelete",
    0x00000100: "RenameOldName",
    0x00000200: "RenameNewName",
    0x00000400: "SecurityChange",
    0x00000800: "Supplement",
    0x00001000: "RenameResource",
    0x00002000: "UnlinkResource",
    0x00080000: "CompressionChange",
    0x00100000: "ObjectIDChange",
    0x00200000: "RecoveryRequested",
    0x01000000: "JournalAccess",
}


def filetime_to_dt(raw: int) -> datetime:
    return FILETIME_EPOCH_START + timedelta(microseconds=raw // 10)


def load_paths(fls_mac: str) -> dict:
    """MFT-номер -> путь. Берём строки fls -m, где атрибут 48 ($FILE_NAME)."""
    paths: dict[int, str] = {}
    with open(fls_mac, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            parts = line.rstrip("\n").split("|")
            if len(parts) < 4:
                continue
            ident = parts[2]
            mft = ident.split("-")[0]
            if not mft.isdigit():
                continue
            name = parts[1]
            name = name.replace(" ($FILE_NAME)", "")
            if name.startswith("M:"):
                name = name[2:]
            idx = int(mft)
            # у одной записи может быть два $FN (длинное и 8.3) — сохраняем первый
            paths.setdefault(idx, name)
    return paths


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2

    data = open(sys.argv[1], "rb").read()
    paths = load_paths(sys.argv[2])
    lo = int(sys.argv[3]) if len(sys.argv) > 3 else None
    hi = int(sys.argv[4]) if len(sys.argv) > 4 else None

    interesting = 0x00000001 | 0x00000100 | 0x00000200 | 0x00000020 | 0x00000040

    # Поток $J разреженный: между пачками записей стоят нулевые области.
    # Поэтому ищем не последовательным обходом (он обрывается на первом нуле),
    # а по сигнатуре заголовка: rec_len(4) + MajorVersion=2,MinorVersion=0.
    SIG = b"\x02\x00\x00\x00"
    starts = []
    pos = 8
    while True:
        pos = data.find(SIG, pos)
        if pos < 0:
            break
        rec_off = pos - 4
        if rec_off >= 0:
            rec_len = struct.unpack_from("<I", data, rec_off)[0]
            if 60 <= rec_len <= 0x1000 and rec_off + rec_len <= len(data):
                starts.append(rec_off)
        pos += 1

    total = 0
    shown = 0
    for off in starts:
        rec_len = struct.unpack_from("<I", data, off)[0]
        (file_ref, parent_ref, _usn, ts, reason, _secid, _attrs,
         name_len, name_off) = struct.unpack_from("<QQQQIQIHH", data, off + 8)
        mft_idx = file_ref & 0xFFFFFFFFFFFF
        raw_name = data[off + name_off: off + name_off + name_len]
        try:
            name = raw_name.decode("utf-16-le", errors="replace")
        except Exception:
            name = repr(raw_name[:40])
        total += 1
        dt = filetime_to_dt(ts)
        epoch = int((dt - datetime(1970, 1, 1)).total_seconds())
        if reason & interesting:
            interesting_n = sum(1 for bit, label in REASONS.items() if reason & bit)
            if interesting_n:
                interesting += 1
        if (reason & (0x00000100 | 0x00000200 | 0x00000001)) and (
            lo is None or (lo <= epoch <= hi)
        ):
            labels = "|".join(lbl for bit, lbl in sorted(REASONS.items()) if reason & bit)
            cur = paths.get(mft_idx, "?")
            print(f"{dt:%Y-%m-%d %H:%M:%S} UTC reason={labels:<32} "
                  f"mft={mft_idx} name={name!r} path={cur}")
            shown += 1
            if shown >= 200:
                break

    print(f"--- найдено записей по сигнатуре: {total}, показано: {shown} ---", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
