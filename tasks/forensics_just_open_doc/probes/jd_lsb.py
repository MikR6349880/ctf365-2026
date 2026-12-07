#!/usr/bin/env python3
"""Извлечение LSB из восстановленного PNG мёртвого ящика (16x16 RGB)."""
import re, struct, zlib

P = '/home/kali/cases/forensics_just_open_doc/dd2/out/BRG_HEH_DAT_secret.bin'
d = open(P, 'rb').read()
FLAG = re.compile(rb'CTF365\{[^}]{1,200}\}')

# разбор PNG
i = 8
idat = b''
w = h = None
while i + 8 <= len(d):
    ln = struct.unpack('>I', d[i:i+4])[0]
    typ = d[i+4:i+8]
    data = d[i+8:i+8+ln]
    if typ == b'IHDR':
        w, h, bd, ct, comp, filt, inter = struct.unpack('>IIBBBBB', data)
        print(f'IHDR: {w}x{h} bitdepth={bd} colortype={ct} interlace={inter}')
    elif typ == b'IDAT':
        idat += data
    i += 12 + ln

raw = zlib.decompress(idat)
print('распаковано IDAT:', len(raw), 'байт (ожидалось', h * (1 + w * 3), ')')

# unfilter
ch = 3
stride = w * ch
out = bytearray()
prev = bytearray(stride)
pos = 0
for y in range(h):
    f = raw[pos]; pos += 1
    line = bytearray(raw[pos:pos + stride]); pos += stride
    if f == 0:
        pass
    elif f == 1:
        for x in range(ch, stride):
            line[x] = (line[x] + line[x - ch]) & 0xFF
    elif f == 2:
        for x in range(stride):
            line[x] = (line[x] + prev[x]) & 0xFF
    elif f == 3:
        for x in range(stride):
            a = line[x - ch] if x >= ch else 0
            line[x] = (line[x] + ((a + prev[x]) >> 1)) & 0xFF
    elif f == 4:
        for x in range(stride):
            a = line[x - ch] if x >= ch else 0
            b = prev[x]
            c = prev[x - ch] if x >= ch else 0
            p = a + b - c
            pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
            pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
            line[x] = (line[x] + pr) & 0xFF
    out += line
    prev = line
px = bytes(out)
print('пиксельных байт:', len(px))

def bits_to_bytes(bits):
    o = bytearray()
    for k in range(0, len(bits) - 7, 8):
        v = 0
        for j in range(8):
            v = (v << 1) | bits[k + j]
        o.append(v)
    return bytes(o)

hits = []
for plane in (0, 1, 2):
    for order in ('rgb', 'bgr', 'r-only', 'g-only', 'b-only'):
        if order == 'rgb':
            seq = px
        elif order == 'bgr':
            seq = b''.join(px[k:k+3][::-1] for k in range(0, len(px), 3))
        else:
            idx = {'r-only': 0, 'g-only': 1, 'b-only': 2}[order]
            seq = px[idx::3]
        bits = [(b >> plane) & 1 for b in seq]
        for msb in (True, False):
            bb = bits if msb else bits[::-1]
            pt = bits_to_bytes(bb)
            m = FLAG.search(pt)
            pr = sum(1 for c in pt if 32 <= c < 127) / max(1, len(pt))
            if m:
                print(f'!!! ФЛАГ plane={plane} order={order} msb={msb}: {m.group(0).decode()}')
                hits.append(m.group(0))
            if pr > 0.85:
                print(f'  текст plane={plane} {order} msb={msb} печать={pr:.2f}: {pt[:60]!r}')

# столбцовый порядок
for plane in (0, 1):
    col = bytearray()
    for x in range(w):
        for y in range(h):
            col += px[(y * w + x) * 3:(y * w + x) * 3 + 3]
    bits = [(b >> plane) & 1 for b in col]
    pt = bits_to_bytes(bits)
    m = FLAG.search(pt)
    if m:
        print('!!! ФЛАГ column-major plane=%d: %s' % (plane, m.group(0).decode()))
        hits.append(m.group(0))

print('\nитого флагов:', len(hits))
# сохранить картинку для просмотра
open('/home/kali/cases/forensics_just_open_doc/dd2/out/deaddrop.png', 'wb').write(d)
print('PNG сохранён: dd2/out/deaddrop.png')
