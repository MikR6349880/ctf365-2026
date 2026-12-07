#!/usr/bin/env python3
"""Систематический перебор извлечения LSB: порядок каналов, плоскость, упаковка, сдвиг."""
import itertools, re, struct, zlib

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
npix = w * h
FLAG = re.compile(rb'CTF365\{[^}]{1,200}\}')

orders = {'GBR': (1,2,0), 'RGB': (0,1,2), 'BGR': (2,1,0), 'BRG': (2,0,1), 'RBG': (0,2,1), 'GRB': (1,0,2)}
best = []
hits = []
for name, order in orders.items():
    for plane in range(8):
        bits = [(px[p*3 + order[c]] >> plane) & 1 for p in range(npix) for c in range(3)]
        for msb in (True, False):
            for skip in (0, 1, 2, 3, 4, 5, 6, 7):
                bb = bits[skip:]
                out = bytearray()
                for k in range(0, len(bb) - 7, 8):
                    v = 0
                    for j in range(8):
                        v = (v << 1) | bb[k+j] if msb else (v >> 1) | (bb[k+j] << 7)
                    out.append(v)
                pt = bytes(out)
                m = FLAG.search(pt)
                if m:
                    print(f'!!! ФЛАГ {name} plane={plane} msb={msb} skip={skip}: {m.group(0).decode()}')
                    hits.append(m.group(0))
                pr = sum(1 for c in pt if 32 <= c < 127) / max(1, len(pt))
                if pr > 0.75:
                    best.append((pr, name, plane, msb, skip, pt[:60]))
best.sort(reverse=True)
print('\nлучшие по печатности:')
for pr, name, plane, msb, skip, head in best[:12]:
    print(f'  {pr:.2f} {name} plane={plane} msb={msb} skip={skip} {head!r}')
print('\nфлагов:', len(hits))
