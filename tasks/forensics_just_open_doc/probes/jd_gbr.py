#!/usr/bin/env python3
"""Извлечение точно по коду FUN_1800027d0.

Код: pixel = bit_index / 3 (умножение на 0xAAAAAAAAAAAAAAAB, старшие 64, >>1),
     ch = bit_index % 3,
     ch==0 -> px[pixel*3 + 1]  (G)
     ch==1 -> px[pixel*3 + 2]  (B)
     ch==2 -> px[pixel*3 + 0]  (R)
     бит = значение & 1.
То есть порядок каналов G,B,R — циклический сдвиг, а не R,G,B.
"""
import re, struct, zlib

P = '/home/kali/cases/forensics_just_open_doc/dd2/out/BRG_HEH_DAT_secret.bin'
d = open(P, 'rb').read()
i = 8; idat = b''; w = h = None
while i + 8 <= len(d):
    ln = struct.unpack('>I', d[i:i+4])[0]; typ = d[i+4:i+8]; data = d[i+8:i+8+ln]
    if typ == b'IHDR':
        w, h, bd, ct, comp, filt, inter = struct.unpack('>IIBBBBB', data)
    elif typ == b'IDAT':
        idat += data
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
print(f'{w}x{h}, пикселей {npix}, байт {len(px)}')

FLAG = re.compile(rb'CTF365\{[^}]{1,200}\}')

def extract(order, msb=True, plane=0):
    bits = []
    for k in range(npix * 3):
        pixel, ch = divmod(k, 3)
        off = order[ch]
        bits.append((px[pixel*3 + off] >> plane) & 1)
    out = bytearray()
    rng = range(0, len(bits) - 7, 8)
    for k in rng:
        v = 0
        for j in range(8):
            v = (v << 1) | bits[k+j] if msb else (v >> 1) | (bits[k+j] << 7)
        out.append(v)
    return bytes(out)

orders = {
    'GBR (как в коде)': (1, 2, 0),
    'RGB': (0, 1, 2),
    'BGR': (2, 1, 0),
    'BRG': (2, 0, 1),
    'RBG': (0, 2, 1),
    'GRB': (1, 0, 2),
}
hits = []
for name, order in orders.items():
    for msb in (True, False):
        pt = extract(order, msb)
        m = FLAG.search(pt)
        pr = sum(1 for c in pt if 32 <= c < 127) / max(1, len(pt))
        tag = ''
        if m:
            tag = '   <<< ФЛАГ: ' + m.group(0).decode()
            hits.append(m.group(0))
        print(f'  {name:18s} msb={msb!s:5s} печать={pr:.2f} {pt[:48]!r}{tag}')

print('\n══════════ флаг ══════════')
for f in dict.fromkeys(hits):
    print(f.decode())
if not hits:
    print('нет — пробуем другие плоскости')
    for plane in (1, 2, 3):
        pt = extract((1, 2, 0), True, plane)
        m = FLAG.search(pt)
        if m:
            print('plane', plane, m.group(0).decode())
