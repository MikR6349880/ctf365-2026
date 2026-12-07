#!/usr/bin/env python3
"""Хвост LSB-потока после адреса C2 — дешифровка ключами конфигурации."""
import hashlib, re, struct, zlib
from Cryptodome.Cipher import AES, ARC4, ChaCha20

P = '/home/kali/cases/forensics_just_open_doc/dd2/out/BRG_HEH_DAT_secret.bin'
d = open(P, 'rb').read()
i = 8; idat = b''
while i + 8 <= len(d):
    ln = struct.unpack('>I', d[i:i+4])[0]; typ = d[i+4:i+8]; data = d[i+8:i+8+ln]
    if typ == b'IHDR': w, h, bd, ct, _, _, _ = struct.unpack('>IIBBBBB', data)
    elif typ == b'IDAT': idat += data
    i += 12 + ln
raw = zlib.decompress(idat)
stride = w * 3
px = bytearray(); prev = bytearray(stride); pos = 0
for y in range(h):
    f = raw[pos]; pos += 1
    line = bytearray(raw[pos:pos+stride]); pos += stride
    if f == 1:
        for x in range(3, stride): line[x] = (line[x] + line[x-3]) & 255
    elif f == 2:
        for x in range(stride): line[x] = (line[x] + prev[x]) & 255
    elif f == 3:
        for x in range(stride):
            a = line[x-3] if x >= 3 else 0
            line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
    elif f == 4:
        for x in range(stride):
            a = line[x-3] if x >= 3 else 0
            b = prev[x]; c = prev[x-3] if x >= 3 else 0
            p = a + b - c
            pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
            pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
            line[x] = (line[x] + pr) & 255
    px += line; prev = line
px = bytes(px)
bits = []
for k in range(w * h * 3):
    pixel, ch = divmod(k, 3)
    bits.append(px[pixel*3 + (1, 2, 0)[ch]] & 1)
stream = bytes(int(''.join(map(str, bits[k:k+8])), 2) for k in range(0, len(bits)-7, 8))

AESKEY = bytes.fromhex('584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10')
IV = bytes.fromhex('2a51050c3f8814c0ef0bf0aad99e5337')
SECRET = b'TrustUs_DeadDrop_RC4_Secret_2026!'
FLAG = re.compile(rb'CTF365\{[^}]{1,200}\}')

print('поток:', len(stream), 'байт')
print('hex:', stream.hex())
tails = {'после 4+19': stream[23:], 'после 4+19+4': stream[27:], 'весь поток': stream,
         'после 19': stream[19:], 'с 4-го байта': stream[4:]}
KEYS = {'cfg32': AESKEY, 'cfg16a': AESKEY[:16], 'cfg16b': AESKEY[16:],
        'sha256(secret)': hashlib.sha256(SECRET).digest(),
        'sha256(cfg32)': hashlib.sha256(AESKEY).digest(),
        'secret': SECRET}
IVS = {'cfg': IV, 'zero': b'\x00'*16, 'md5key': hashlib.md5(AESKEY).digest(),
       'key16': AESKEY[:16], 'ct16': None}

hits = []
for tn, tail in tails.items():
    for kn, k in KEYS.items():
        if len(k) in (16, 24, 32):
            for ivn, iv in IVS.items():
                ivv = tail[:16] if iv is None else iv
                body = tail[16:] if iv is None else tail
                for mode, name in ((AES.MODE_CTR, 'ctr'), (AES.MODE_CFB, 'cfb'), (AES.MODE_OFB, 'ofb')):
                    try:
                        if mode == AES.MODE_CTR:
                            pt = AES.new(k, mode, nonce=b'', initial_value=ivv).decrypt(body)
                        else:
                            pt = AES.new(k, mode, ivv, segment_size=128).decrypt(body)
                    except Exception:
                        continue
                    m = FLAG.search(pt)
                    pr = sum(1 for c in pt if 32 <= c < 127) / max(1, len(pt))
                    if m:
                        print(f'!!! ФЛАГ {tn}|{name}|{kn}|{ivn}: {m.group(0).decode()}')
                        hits.append(m.group(0))
                    elif pr > 0.8:
                        print(f'  текст {tn}|{name}|{kn}|{ivn} печать={pr:.2f}: {pt[:60]!r}')
                if len(body) % 16 == 0:
                    pt = AES.new(k, AES.MODE_CBC, ivv).decrypt(body)
                    m = FLAG.search(pt)
                    if m:
                        print(f'!!! ФЛАГ {tn}|cbc|{kn}|{ivn}: {m.group(0).decode()}')
                        hits.append(m.group(0))
        pt = ARC4.new(k).decrypt(tail)
        m = FLAG.search(pt)
        pr = sum(1 for c in pt if 32 <= c < 127) / max(1, len(pt))
        if m:
            print(f'!!! ФЛАГ {tn}|rc4|{kn}: {m.group(0).decode()}')
            hits.append(m.group(0))
        elif pr > 0.8:
            print(f'  текст {tn}|rc4|{kn} печать={pr:.2f}: {pt[:60]!r}')
        if len(k) == 32:
            for nn, nv in (('cfg12', IV[:12]), ('zero', b'\x00'*12), ('tail12', tail[:12])):
                pt = ChaCha20.new(key=k, nonce=nv).decrypt(tail)
                m = FLAG.search(pt)
                if m:
                    print(f'!!! ФЛАГ {tn}|chacha|{kn}|{nn}: {m.group(0).decode()}')
                    hits.append(m.group(0))

print('\nитого:', len(hits))
for f in dict.fromkeys(hits):
    print(f.decode())
