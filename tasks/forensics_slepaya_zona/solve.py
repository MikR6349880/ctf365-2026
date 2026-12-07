#!/usr/bin/env python3
"""Задача «Слепая зона» (Forensics, Сложный) — forza_hard.zip.

Полное восстановление экфильтрованных данных по цепочке:

  pcapng -> TCP (дедуп по номеру последовательности)
         -> TLS 1.3 records -> AES-256-GCM (AAD = 5-байтный заголовок записи)
            ключи: HKDF-Expand-Label от traffic-секретов, найденных в дампе памяти
            (строки CLIENT/SERVER_(HANDSHAKE_)?TRAFFIC_SECRET <client_random> <secret>)
         -> HTTP/1.1 Upgrade -> WebSocket (снятие маски)
         -> прикладной протокол vsc (магия b7 31) -> AES-256-GCM
            ключи: HKDF-цепочка, выведенная из libvsc-transport.so
            (FUN_001016e0 / FUN_001017d0 / FUN_00101360)
         -> transfer-части по 2048 байта -> ZSTD-распаковка со словарём -> tar -> флаг

Работает на Kali; требует tshark, python3, pycryptodome, zstandard.
"""
import argparse, collections, hashlib, hmac, json, os, re, struct, subprocess, sys, tarfile, zlib
from Cryptodome.Cipher import AES
import zstandard as zstd

FLAG_RE = re.compile(rb"CTF365\{[^}]{1,200}\}")

# ---- типы сообщений vsc (строки .rodata libvsc-transport.so) ----
VTYPES = {0x01: "hello", 0x11: "task", 0x12: "result", 0x20: "dictionary",
          0x30: "open", 0x31: "data", 0x40: "close", 0x7e: "rekey", 0x80: "resume"}


def hkdf_expand(prk, info, L):
    out = b""; t = b""; i = 1
    while len(out) < L:
        t = hmac.new(prk, t + info + bytes([i]), hashlib.sha256).digest()
        out += t; i += 1
    return out[:L]


def hkdf(ikm, salt, info, L):
    """HKDF-SHA256: PRK = HMAC(salt, ikm), затем Expand(PRK, info, L)."""
    return hkdf_expand(hmac.new(salt, ikm, hashlib.sha256).digest(), info, L)


def tls_expand(secret, label, L):
    """HKDF-Expand-Label (RFC 8446 7.1) для TLS 1.3."""
    h = hashlib.sha384 if len(secret) == 48 else hashlib.sha256
    lbl = b"tls13 " + label
    info = L.to_bytes(2, "big") + bytes([len(lbl)]) + lbl + bytes([0])
    out = b""; t = b""; i = 1
    while len(out) < L:
        t = hmac.new(secret, t + info + bytes([i]), h).digest()
        out += t; i += 1
    return out[:L]


def tshark(pcap, *args):
    return subprocess.run(["tshark", "-r", pcap, *args],
                          capture_output=True, text=True, errors="replace").stdout


def collect_tcp(pcap):
    """Сегменты TCP; возврат {(stream, направление): собранный поток}.

    Дедупликация обязательна: в дампе есть ре-трансмиссии, а `tcp.payload`
    выдаёт и оригинал, и повтор. Байты раскладываются по относительному seq.
    """
    out = tshark(pcap, "-T", "fields", "-E", "separator=|", "-E", "occurrence=f",
                 "-e", "tcp.stream", "-e", "ip.src", "-e", "tcp.seq", "-e", "tcp.payload")
    segs = collections.defaultdict(list)
    for line in out.splitlines():
        p = line.split("|")
        if len(p) < 4 or not p[3]:
            continue
        try:
            sid, seq = int(p[0]), int(p[2])
        except ValueError:
            continue
        d = "c2s" if p[1].startswith("10.") else "s2c"
        segs[(sid, d)].append((seq, bytes.fromhex(re.sub(r"[^0-9a-fA-F]", "", p[3]))))
    streams = {}
    for k, lst in segs.items():
        base = min(s for s, _ in lst)
        lst = [(s - base, b) for s, b in lst]
        buf = bytearray(max(s + len(b) for s, b in lst))
        for s, b in lst:
            buf[s:s + len(b)] = b
        streams[k] = bytes(buf)
    return streams


def tls_secrets_from_memory(regions_dir):
    pat = re.compile(
        rb"((?:CLIENT|SERVER)_(?:HANDSHAKE_)?TRAFFIC_SECRET(?:_0)?) ([0-9a-f]{64}) ([0-9a-f]{64,96})")
    keys = collections.defaultdict(dict)
    for fn in sorted(os.listdir(regions_dir)):
        d = open(os.path.join(regions_dir, fn), "rb").read()
        for lab, rnd, sec in pat.findall(d):
            keys[rnd.decode()][lab.decode()] = bytes.fromhex(sec.decode())
    return keys


def vsc_blobs_from_memory(regions_dir):
    """256-байтные блобы `VSC\\x03`: salt(16)+ikm(32)+sid(8), crc32 по первым 252 байтам."""
    res = []
    for fn in sorted(os.listdir(regions_dir)):
        d = open(os.path.join(regions_dir, fn), "rb").read()
        i = 0
        while True:
            i = d.find(b"VSC\x03", i)
            if i < 0:
                break
            if len(d) - i >= 256:
                b = d[i:i + 256]
                if zlib.crc32(b[:252]) & 0xffffffff == struct.unpack_from("<I", b, 252)[0]:
                    res.append((f"{fn}@{i:#x}", b))
            i += 4
    return res


def tls_records(blob):
    i = 0; out = []
    while i + 5 <= len(blob):
        ct = blob[i]
        ln = int.from_bytes(blob[i + 3:i + 5], "big")
        if ct not in (20, 21, 22, 23) or ln > 18432 or i + 5 + ln > len(blob):
            break
        out.append((blob[i:i + 5], ct, blob[i + 5:i + 5 + ln]))
        i += 5 + ln
    return out


def tls_decrypt_dir(blob, hs_secret, ap_secret):
    """Расшифровка TLS 1.3 в одном направлении.

    Счётчики записей ведутся ОТДЕЛЬНО для handshake- и app-ключей: Finished клиента
    приходит в записи с внешним content_type=23, и при едином счётчике съезжает вся
    нумерация — теги перестают сходиться начиная с первой же app-data записи.
    """
    kh, ih = tls_expand(hs_secret, b"key", 32), tls_expand(hs_secret, b"iv", 12)
    ka, ia = tls_expand(ap_secret, b"key", 32), tls_expand(ap_secret, b"iv", 12)
    sh = sa = 0; okh = oka = bad = plain_hs = 0; out = bytearray()
    for hdr, ct, data in tls_records(blob):
        if ct == 20:                      # ChangeCipherSpec — не шифруется
            continue
        if ct == 22 and not okh and not oka and not plain_hs:
            # открытое рукопожатие до перехода на шифрование (ClientHello, ServerHello)
            plain_hs += 1
            out += data
            continue
        for key, iv, seq in ((ka, ia, sa), (kh, ih, sh)):
            nonce = bytes(x ^ y for x, y in zip(iv, seq.to_bytes(12, "big")))
            c = AES.new(key, AES.MODE_GCM, nonce=nonce)
            c.update(hdr)                 # AAD = заголовок записи TLS 1.3
            try:
                pt = c.decrypt_and_verify(data[:-16], data[-16:])
            except ValueError:
                continue
            if ct == 23:
                sa = seq + 1; oka += 1
            else:
                sh = seq + 1; okh += 1
            n = len(pt)
            while n and pt[n - 1] == 0:
                n -= 1
            out += pt[:n - 1] if n else b""
            break
        else:
            bad += 1
    return bytes(out), dict(handshake=okh, app=oka, failed=bad, plain=plain_hs)


def skip_http(pt):
    i = pt.find(b"\r\n\r\n")
    return pt[i + 4:] if i >= 0 else pt


def ws_frames(blob):
    i = 0; out = []
    while i + 2 <= len(blob):
        b0, b1 = blob[i], blob[i + 1]
        op = b0 & 0x0F; masked = (b1 >> 7) & 1; ln = b1 & 0x7F; j = i + 2
        if ln == 126:
            ln = int.from_bytes(blob[j:j + 2], "big"); j += 2
        elif ln == 127:
            ln = int.from_bytes(blob[j:j + 8], "big"); j += 8
        mk = b""
        if masked:
            mk = blob[j:j + 4]; j += 4
        if j + ln > len(blob):
            break
        pay = blob[j:j + ln]
        if masked:
            pay = bytes(x ^ mk[k % 4] for k, x in enumerate(pay))
        out.append((op, pay)); i = j + ln
    return out


def vsc_frames(blob):
    """Кадр vsc: magic b731 | ver | epoch | dir | hlen(BE16)=32 | sid(8) |
    nonce(8) | rsv(4) | len(BE32), затем тело len байт (AAD = 32-байтный заголовок)."""
    i = 0; out = []
    while i + 32 <= len(blob):
        if blob[i:i + 2] != b"\xb7\x31":
            j = blob.find(b"\xb7\x31", i + 1)
            if j < 0:
                break
            i = j; continue
        hlen = int.from_bytes(blob[i + 6:i + 8], "big")
        ln = struct.unpack_from(">I", blob, i + 28)[0]
        if hlen < 32 or ln < 16 or i + hlen + ln > len(blob):
            break
        out.append((blob[i:i + hlen], blob[i + hlen:i + hlen + ln]))
        i += hlen + ln
    return out


def vsc_open(blob):
    sid = blob[56:64]
    return sid, hkdf(blob[24:56], blob[8:24], b"vsc/session\x00" + sid, 32)


def vsc_key(session, sid, epoch, dr):
    lbl = b"vsc/c2s" if dr == 0 else b"vsc/s2c"
    return hkdf(session, sid, lbl + b"\x00\x00\x00" + bytes([epoch]), 36)


def vsc_decrypt(hdr, body, km):
    iv = km[32:36] + hdr[16:24]
    c = AES.new(km[:32], AES.MODE_GCM, nonce=iv)
    c.update(hdr)
    return c.decrypt_and_verify(body[:-16], body[-16:])


def inner_split(pt):
    t, fl = pt[0], pt[1]
    ln = int.from_bytes(pt[2:4], "big")
    return t, fl, pt[4:4 + ln], pt[4 + ln:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("evidence", help="каталог extracted (с evidence/…)")
    a = ap.parse_args()
    ev = os.path.join(a.evidence, "evidence") if os.path.isdir(os.path.join(a.evidence, "evidence")) else a.evidence
    pcap = os.path.join(ev, "edge_20261016.pcapng")
    regions = os.path.join(ev, "process", "regions")

    streams = collect_tcp(pcap)
    print(f"TCP-потоков собрано: {len(streams)}")
    for k in sorted(streams):
        if streams[k] and len(streams[k]) > 5000:
            print(f"  стрим {k}: {len(streams[k])} байт")

    keys = tls_secrets_from_memory(regions)
    print(f"client_random с секретами в памяти: {len(keys)}")
    rnd_of = {}
    out = tshark(pcap, "-Y", "tls.handshake.type==1", "-T", "fields", "-E", "separator=|",
                 "-E", "occurrence=f", "-e", "tcp.stream", "-e", "tls.handshake.random")
    for line in out.splitlines():
        p = line.split("|")
        if len(p) >= 2 and p[1]:
            rnd_of[int(p[0])] = p[1]

    blobs = vsc_blobs_from_memory(regions)
    print(f"VSC-блобов с валидным crc32: {len(blobs)}")
    sessions = {}
    for addr, b in blobs:
        sid, sk = vsc_open(b)
        sessions.setdefault(sid, {})[0] = sk
        print(f"  {addr}: sid={sid.hex()} session={sk.hex()}")

    rawrec = []
    for sid in sorted(rnd_of):
        rnd = rnd_of[sid]
        if rnd not in keys:
            continue
        for d in ("c2s", "s2c"):
            blob = streams.get((sid, d))
            if not blob:
                continue
            lab = "CLIENT" if d == "c2s" else "SERVER"
            try:
                pt, st = tls_decrypt_dir(
                    blob, keys[rnd][f"{lab}_HANDSHAKE_TRAFFIC_SECRET"],
                    keys[rnd][f"{lab}_TRAFFIC_SECRET_0"])
            except KeyError:
                continue
            wsdata = b"".join(p for op, p in ws_frames(skip_http(pt)) if op in (0, 1, 2))
            for hdr, body in vsc_frames(wsdata):
                rawrec.append(dict(stream=sid, dirn=d, epoch=hdr[4], dr=hdr[5],
                                   sid8=hdr[8:16], hdr=hdr, body=body, plain=None))
            print(f"стрим {sid} {d}: TLS hs_ok={st['handshake']} app_ok={st['app']} "
                  f"открытых={st['plain']} сбой={st['failed']}, plaintext {len(pt)} байт")

    print(f"\nvsc-записей собрано: {len(rawrec)}")
    rounds = 0
    while rounds < 12:
        rounds += 1
        changed = False
        for r in rawrec:
            if r["plain"] is not None:
                continue
            ep = sessions.get(r["sid8"], {})
            sk = ep.get(r["epoch"])
            if sk is None:
                continue
            try:
                r["plain"] = vsc_decrypt(r["hdr"], r["body"],
                                         vsc_key(sk, r["sid8"], r["epoch"], r["dr"]))
            except ValueError:
                continue
            changed = True
            t, fl, js, data = inner_split(r["plain"])
            if t == 0x7E:
                obj = json.loads(js.decode())
                nk = hmac.new(sk, b"vsc/rotate\x00" + data[:32] + b"\x00\x00\x00"
                              + bytes([obj["epoch"]]), hashlib.sha256).digest()
                sessions[r["sid8"]][obj["epoch"]] = nk
                print(f"  rekey sid={r['sid8'].hex()}: epoch {r['epoch']} -> {obj['epoch']}, "
                      f"barrier={obj.get('barrier')}")
        if not changed:
            break
    done = sum(1 for r in rawrec if r["plain"])
    print(f"расшифровано vsc-записей: {done} из {len(rawrec)} (раундов {rounds})")

    dictionary = None
    metas = {}
    chunks = collections.defaultdict(dict)
    for r in rawrec:
        if not r["plain"]:
            continue
        t, fl, js, data = inner_split(r["plain"])
        try:
            obj = json.loads(js.decode("utf-8", "replace"))
        except Exception:
            continue
        if t == 0x20:
            dictionary = data[:obj["bytes"]]
        elif t == 0x30:
            metas[obj["transfer"]] = obj
        elif t == 0x31:
            chunks[obj["transfer"]][obj["offset"]] = (data[:obj["length"]], obj.get("crc32"))

    print(f"\nсловарь ZSTD: {len(dictionary) if dictionary else 0} байт")
    flags = set()
    for tid, m in sorted(metas.items()):
        want = m["stored_size"]
        buf = bytearray(want); bad = 0
        for off, (data, crc) in sorted(chunks[tid].items()):
            if crc and zlib.crc32(data) & 0xffffffff != int(crc, 16):
                bad += 1
            buf[off:off + len(data)] = data
        stored = bytes(buf)
        sha = hashlib.sha256(stored).hexdigest()
        print(f"\ntransfer #{tid} {m['name']}: частей {len(chunks[tid])}, "
              f"собрано {len(stored)} из {want} байт, ошибок crc32 {bad}")
        print(f"  stored sha256 {'СОВПАДАЕТ' if sha == m['stored_sha256'] else 'НЕ совпадает'}")
        if sha != m["stored_sha256"]:
            continue
        dec = zstd.ZstdDecompressor(
            dict_data=zstd.ZstdCompressionDict(dictionary)).decompress(
            stored, max_output_size=m["size"] + 4096)
        print(f"  распаковано {len(dec)} байт, sha256 "
              f"{'СОВПАДАЕТ' if hashlib.sha256(dec).hexdigest() == m['sha256'] else 'НЕ совпадает'}")
        tf = tarfile.open(fileobj=__import__("io").BytesIO(dec))
        for ti in tf.getmembers():
            print(f"    - {ti.name}  {ti.size}")
            f = tf.extractfile(ti)
            if f:
                content = f.read()
                for mm in FLAG_RE.findall(content):
                    flags.add(mm.decode())
                    print(f"      !!! ФЛАГ: {mm.decode()}")

    print("\n===== ИТОГ =====")
    for f in sorted(flags):
        print(f)
    return 0 if flags else 1


if __name__ == "__main__":
    sys.exit(main())
