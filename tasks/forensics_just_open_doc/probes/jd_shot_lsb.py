#!/usr/bin/env python3
"""LSB-поиск по скриншоту C2 (все порядки каналов и плоскости)."""
import re, struct, zlib
P = '/home/kali/cases/forensics_just_open_doc/c2/screenshot.png'
d = open(P, 'rb').read()
i = 8; idat = b''
while i + 8 <= len(d):
    ln = struct.unpack('>I', d[i:i+4])[0]; typ = d[i+4:i+8]; data = d[i+8:i+8+ln]
    if typ == b'IHDR': w, h, bd, ct, comp, filt, inter = struct.unpack('>IIBBBBB', data)
    elif typ == b'IDAT': idat += data
    i += 12 + ln
print(f'IHDR {w}x{h} bd={bd} ct={ct} interlace={inter}')
raw = zlib.decompress(idat)
ch = {0:1, 2:3, 3:1, 4:2, 6:4}[ct]
stride = w * ch
px = bytearray(); prev = bytearray(stride); pos = 0
for y in range(h):
    f = raw[pos]; pos += 1
    line = bytearray(raw[pos:pos+stride]); pos += stride
    if f == 1:
        for x in range(ch, stride): line[x] = (line[x] + line[x-ch]) & 255
    elif f == 2:
        for x in range(stride): line[x] = (line[x] + prev[x]) & 255
    elif f == 3:
        for x in range(stride):
            a = line[x-ch] if x >= ch else 0
            line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
    elif f == 4:
        for x in range(stride):
            a = line[x-ch] if x >= ch else 0
            b = prev[x]; c = prev[x-ch] if x >= ch else 0
            p = a + b - c
            pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
            pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
            line[x] = (line[x] + pr) & 255
    px += line; prev = line
px = bytes(px)
print('пиксельных байт:', len(px))
FLAG = re.compile(rb'CTF365\{[^}]{1,200}\}')
orders = {'RGB': (0,1,2), 'GBR': (1,2,0), 'BGR': (2,1,0), 'BRG': (2,0,1), 'RBG': (0,2,1), 'GRB': (1,0,2)}
hits = []
for name, order in orders.items():
    for plane in (0, 1):
        bits = [(px[p*ch + order[c]] >> plane) & 1 for p in range(w*h) for c in range(3)]
        out = bytearray()
        for k in range(0, len(bits)-7, 8):
            v = 0
            for j in range(8): v = (v << 1) | bits[k+j]
            out.append(v)
        pt = bytes(out)
        m = FLAG.search(pt)
        if m:
            print(f'!!! ФЛАГ {name} plane={plane}: {m.group(0).decode()}')
            hits.append(m.group(0))
        else:
            pr = sum(1 for c in pt[:200] if 32 <= c < 127) / 200
            print(f'  {name} plane={plane} печать(первые200)={pr:.2f} {pt[:24]!r}')
print('флагов:', len(hits))
