#!/usr/bin/env python3
"""Поток LSB (порядок G,B,R по коду) — последовательность полей с 4-байтовой длиной (BE)."""
import re, struct, zlib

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

bits = []
for k in range(npix * 3):
    pixel, ch = divmod(k, 3)
    off = (1, 2, 0)[ch]          # G, B, R — как в FUN_1800027d0
    bits.append(px[pixel*3 + off] & 1)
stream = bytearray()
for k in range(0, len(bits) - 7, 8):
    v = 0
    for j in range(8):
        v = (v << 1) | bits[k+j]
    stream.append(v)
stream = bytes(stream)
print('всего байт потока:', len(stream))
print('hex:', stream.hex())
print()

FLAG = re.compile(rb'CTF365\{[^}]{1,200}\}')
pos = 0
n = 0
while pos + 4 <= len(stream):
    ln = struct.unpack('>I', stream[pos:pos+4])[0]
    pos += 4
    if ln == 0 or pos + ln > len(stream):
        print(f'  поле {n}: длина {ln} не помещается (остаток {len(stream)-pos}) — стоп')
        break
    val = stream[pos:pos+ln]
    pos += ln
    n += 1
    printable = all(32 <= c < 127 for c in val)
    print(f'  поле {n}: длина {ln}  {"ASCII" if printable else "binary"}  {val!r}')
    m = FLAG.search(val)
    if m:
        print('      !!! ФЛАГ:', m.group(0).decode())

print('\n══════════ поиск флага по всему потоку ══════════')
m = FLAG.search(stream)
print(m.group(0).decode() if m else 'нет в сыром потоке')
# остаток после разбора
if pos < len(stream):
    print('остаток:', stream[pos:].hex())
