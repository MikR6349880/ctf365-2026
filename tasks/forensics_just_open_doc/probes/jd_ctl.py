#!/usr/bin/env python3
"""Контроль: мои пиксели против независимого декодера + типы фильтров по строкам."""
import struct, zlib
P = '/home/kali/cases/forensics_just_open_doc/dd2/out/BRG_HEH_DAT_secret.bin'
d = open(P, 'rb').read()
i = 8; idat = b''
while i + 8 <= len(d):
    ln = struct.unpack('>I', d[i:i+4])[0]; typ = d[i+4:i+8]; data = d[i+8:i+8+ln]
    if typ == b'IHDR': w, h, bd, ct, _, _, _ = struct.unpack('>IIBBBBB', data)
    elif typ == b'IDAT': idat += data
    i += 12 + ln
raw = zlib.decompress(idat)
print('типы фильтров по строкам:', [raw[y*(w*3+1)] for y in range(h)])

try:
    from PIL import Image
    import io
    im = Image.open(io.BytesIO(d)).convert('RGB')
    ref = im.tobytes()
    print('PIL есть, пикселей:', len(ref))
except Exception as e:
    ref = None
    print('PIL недоступен:', e)

stride = w*3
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
if ref is not None:
    diff = [k for k in range(min(len(px), len(ref))) if px[k] != ref[k]]
    print('расхождений с PIL:', len(diff), 'первые:', diff[:20])
    if diff:
        k = diff[0]
        print('  первое расхождение: строка', k//stride, 'байт', k%stride, 'мой', px[k], 'PIL', ref[k])
else:
    print('мой первый пиксель:', px[:12].hex())
