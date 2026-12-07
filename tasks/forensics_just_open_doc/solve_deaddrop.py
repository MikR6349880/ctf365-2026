#!/usr/bin/env python3
"""«Просто открыл документ...» — восстановление адреса C2 из мёртвого ящика.

Цепочка (восстановлена по коду третьей стадии, TrustUsAgent.dll):
  1. FUN_180003a70 вырезает hex между маркерами BRG_HEH_DAT### … ###BRG_HEH_DAT
     со страницы профиля (мёртвый ящик из конфигурации C2).
  2. FUN_180001270 — стандартный RC4, ключ = config[2] = TrustUs_DeadDrop_RC4_Secret_2026!.
  3. FUN_1800027d0 — разбор PNG: сигнатура, IHDR (bitdepth 8, colortype 2/6), IDAT, IEND;
     ручной inflate zlib, unfilter (типы 0..4, Paeth).
  4. Извлечение LSB: bit_index -> pixel = bit_index/3, ch = bit_index%3,
     порядок каналов G,B,R (ch0->+1, ch1->+2, ch2->+0), бит = значение & 1,
     упаковка MSB-first; читается 4-байтовая длина (BE), затем ровно столько байт.

Результат: адрес C2. Остальные LSB — шум самой картинки (код читает только первое поле).
"""
import base64, html, re, struct, sys, zlib
from Cryptodome.Cipher import ARC4

SECRET = b'TrustUs_DeadDrop_RC4_Secret_2026!'
MARKER = 'BRG_HEH_DAT'


def extract_blocks(page_html):
    t = re.sub(r'<(script|style)\b.*?</\1>', ' ', page_html, flags=re.S | re.I)
    t = html.unescape(re.sub(r'<[^>]+>', '\n', t))
    flat = re.sub(r'[ \t]+', ' ', t)
    m = re.search(MARKER + r'#{2,3}\s*([0-9a-fA-F\s]+?)\s*#{2,3}' + MARKER, flat)
    if not m:
        raise SystemExit('маркер BRG_HEH_DAT не найден на странице')
    hx = re.sub(r'[^0-9a-fA-F]', '', m.group(1))
    return bytes.fromhex(hx)


def rc4(data, key=SECRET):
    return ARC4.new(key).decrypt(data)


def png_pixels(png):
    if png[:8] != b'\x89PNG\r\n\x1a\n':
        raise SystemExit('после RC4 не PNG: %r' % png[:8])
    i = 8
    idat = b''
    w = h = None
    while i + 8 <= len(png):
        ln = struct.unpack('>I', png[i:i+4])[0]
        typ = png[i+4:i+8]
        data = png[i+8:i+8+ln]
        if typ == b'IHDR':
            w, h, bd, ct, comp, filt, inter = struct.unpack('>IIBBBBB', data)
            if bd != 8 or ct not in (2, 6):
                raise SystemExit('неподдерживаемый PNG: bd=%d ct=%d' % (bd, ct))
        elif typ == b'IDAT':
            idat += data
        i += 12 + ln
    raw = zlib.decompress(idat)
    ch = 3 if ct == 2 else 4
    stride = w * ch
    px = bytearray()
    prev = bytearray(stride)
    pos = 0
    for y in range(h):
        f = raw[pos]; pos += 1
        line = bytearray(raw[pos:pos+stride]); pos += stride
        if f == 1:
            for x in range(ch, stride):
                line[x] = (line[x] + line[x-ch]) & 255
        elif f == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif f == 3:
            for x in range(stride):
                a = line[x-ch] if x >= ch else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif f == 4:
            for x in range(stride):
                a = line[x-ch] if x >= ch else 0
                b = prev[x]
                c = prev[x-ch] if x >= ch else 0
                p = a + b - c
                pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        px += line
        prev = line
    return w, h, ch, bytes(px)


def lsb_message(px, w, h, ch):
    """Порядок каналов G,B,R — точно как в FUN_1800027d0."""
    order = (1, 2, 0) if ch == 3 else (1, 2, 0)
    bits = []
    for k in range(w * h * 3):
        pixel, c = divmod(k, 3)
        bits.append(px[pixel*ch + order[c]] & 1)
    stream = bytearray()
    for k in range(0, len(bits) - 7, 8):
        v = 0
        for j in range(8):
            v = (v << 1) | bits[k+j]
        stream.append(v)
    stream = bytes(stream)
    if len(stream) < 4:
        raise SystemExit('поток короче префикса длины')
    ln = struct.unpack('>I', stream[:4])[0]
    return stream[4:4+ln], stream


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else '/home/kali/cases/forensics_just_open_doc/dd2/main.html'
    page = open(src, encoding='utf-8', errors='replace').read()
    blob = extract_blocks(page)
    print('блок %s: %d байт' % (MARKER, len(blob)))
    png = rc4(blob)
    print('после RC4 сигнатура:', png[:8].hex())
    w, h, ch, px = png_pixels(png)
    print('PNG %dx%d, каналов %d, пиксельных байт %d' % (w, h, ch, len(px)))
    msg, stream = lsb_message(px, w, h, ch)
    print('поле (длина %d): %r' % (len(msg), msg))
    print('адрес C2:', msg.decode())
    return msg.decode()


if __name__ == '__main__':
    main()
