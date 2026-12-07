#!/usr/bin/env python3
"""Мёртвый ящик: RC4-секретом из конфигурации, затем проверка сигнатуры PNG.

Код третьей стадии: FUN_180003a70 вырезает hex между маркерами BRG_HEH_DAT###…###BRG_HEH_DAT,
RC4 (FUN_180001270, ключ = config[2] = TrustUs_DeadDrop_RC4_Secret_2026!),
затем FUN_1800027d0 разбирает результат как PNG (сигнатура, IHDR/IDAT/IEND,
bit depth 8, цветотип 2 или 6). Флаг — в пикселях.
"""
import base64, hashlib, html, re, struct, zlib
from Cryptodome.Cipher import ARC4

SRC = '/home/kali/cases/forensics_just_open_doc/dd2/main.html'
SECRET = b'TrustUs_DeadDrop_RC4_Secret_2026!'
PNG = b'\x89PNG\r\n\x1a\n'

d = open(SRC, encoding='utf-8', errors='replace').read()
t = re.sub(r'<(script|style)\b.*?</\1>', ' ', d, flags=re.S | re.I)
t = html.unescape(re.sub(r'<[^>]+>', '\n', t))
flat = re.sub(r'[ \t]+', ' ', t)

blocks = {}
for m in re.finditer(r'([A-Za-z0-9_@$]{4,})(#{2,3})\s*([0-9a-fA-F\s]+?)\s*\2\s*\1', flat):
    hx = re.sub(r'[^0-9a-fA-F]', '', m.group(3))
    if len(hx) >= 16 and len(hx) % 2 == 0:
        blocks[m.group(1)] = bytes.fromhex(hx)
for m in re.finditer(r'BEGIN\${3}\s*([0-9a-fA-F\s]+?)\s*\${3}END', flat):
    hx = re.sub(r'[^0-9a-fA-F]', '', m.group(1))
    if len(hx) % 2 == 0:
        blocks['BEGIN$$$'] = bytes.fromhex(hx)
for m in re.finditer(r'\[([A-Za-z0-9_]+)\]\s*([A-Za-z0-9+/=\s]{20,}?)\s*\[/\1\]', flat):
    b64 = re.sub(r'\s+', '', m.group(2))
    try:
        blocks['b64:' + m.group(1)] = base64.b64decode(b64 + '=' * (-len(b64) % 4))
    except Exception:
        pass

print(f'блоков: {len(blocks)}')
KEYS = {
    'secret': SECRET,
    'sha256(secret)': hashlib.sha256(SECRET).digest(),
    'md5(secret)': hashlib.md5(SECRET).digest(),
    'tb01': b'tb01',
    'secret+tb01': SECRET + b'tb01',
    'tb01+secret': b'tb01' + SECRET,
}
found = []
for tag, ct in blocks.items():
    for kn, k in KEYS.items():
        pt = ARC4.new(k).decrypt(ct)
        sig = pt[:8]
        mark = ''
        if sig == PNG:
            mark = '   <<< PNG!'
            found.append((tag, kn, pt))
        elif pt[:4] in (b'\x89PNG', b'GIF8', b'\xff\xd8\xff\xe0', b'PK\x03\x04', b'%PDF'):
            mark = '   <<< сигнатура: %r' % pt[:4]
            found.append((tag, kn, pt))
        print(f'  {tag:22s} rc4[{kn:16s}] {len(pt):5d} Б  {sig.hex()}{mark}')

print('\n══════════ найдено сигнатур:', len(found), '══════════')
import os
os.makedirs('/home/kali/cases/forensics_just_open_doc/dd2/out', exist_ok=True)
for tag, kn, pt in found:
    fn = f'/home/kali/cases/forensics_just_open_doc/dd2/out/{tag.replace(":","_")}_{kn.replace("(","").replace(")","")}.bin'
    open(fn, 'wb').write(pt)
    print('  сохранено:', fn, len(pt), 'байт')
    if pt[:8] == PNG:
        # разбор чанков
        i = 8
        while i + 8 <= len(pt):
            ln = struct.unpack('>I', pt[i:i+4])[0]
            typ = pt[i+4:i+8].decode('latin1')
            print(f'    чанк {typ} длина {ln}')
            if typ == 'IHDR':
                w, h, bd, ct2 = struct.unpack('>IIBB', pt[i+8:i+18])
                print(f'      {w}x{h}, bitdepth={bd}, colortype={ct2}')
            i += 12 + ln
            if typ == 'IEND':
                break
