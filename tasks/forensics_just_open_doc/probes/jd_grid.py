#!/usr/bin/env python3
"""Мёртвый ящик: перебор НАСТОЯЩИМИ ключами из конфигурации C2 + композиции слоёв.

Конфигурация (восстановлена из третьей стадии, FUN_180008da0):
  url      https://codeby.net/members/zerros.210797/#about
  aeskey   584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10  (AES-256, hex)
  rc4secret TrustUs_DeadDrop_RC4_Secret_2026!
  tag      tb01
Прежний зонд p2 использовал только производные от имён маркеров — самих ключей не трогал.
"""
import base64, hashlib, html, itertools, re, sys
from Cryptodome.Cipher import AES, ARC4, ChaCha20

SRC = '/home/kali/cases/forensics_just_open_doc/dd2/main.html'
AESKEY_HEX = '584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10'
RC4SECRET = b'TrustUs_DeadDrop_RC4_Secret_2026!'
CFG_IV = bytes.fromhex('2a51050c3f8814c0ef0bf0aad99e5337')
FLAG = re.compile(rb'CTF365\{[^}]{1,200}\}')

d = open(SRC, encoding='utf-8', errors='replace').read()
t = re.sub(r'<(script|style)\b.*?</\1>', ' ', d, flags=re.S | re.I)
t = html.unescape(re.sub(r'<[^>]+>', '\n', t))
flat = re.sub(r'[ \t]+', ' ', t)

blocks = {}
# hex-блоки вида TAG###hex###TAG (2 или 3 решётки)
for m in re.finditer(r'([A-Za-z0-9_@$]{4,})(#{2,3})\s*([0-9a-fA-F\s]+?)\s*\2\s*\1', flat):
    hx = re.sub(r'[^0-9a-fA-F]', '', m.group(3))
    if len(hx) >= 16 and len(hx) % 2 == 0:
        blocks[m.group(1)] = bytes.fromhex(hx)
# base64-блоки вида [TAG]b64[/TAG]
for m in re.finditer(r'\[([A-Za-z0-9_]+)\]\s*([A-Za-z0-9+/=\s]{20,}?)\s*\[/\1\]', flat):
    b64 = re.sub(r'\s+', '', m.group(2))
    try:
        blocks['b64:' + m.group(1)] = base64.b64decode(b64 + '=' * (-len(b64) % 4))
    except Exception as e:
        print('  base64 не разобран:', m.group(1), e)
# блок BEGIN$$$hex$$$END (разделитель — доллары, не решётки)
for m in re.finditer(r'BEGIN\${3}\s*([0-9a-fA-F\s]+?)\s*\${3}END', flat):
    hx = re.sub(r'[^0-9a-fA-F]', '', m.group(1))
    if len(hx) >= 16 and len(hx) % 2 == 0:
        blocks['BEGIN$$$'] = bytes.fromhex(hx)
# блок с двоеточием-разделителем, если такой есть
for m in re.finditer(r'([A-Za-z0-9_@$]{4,})={2,}\s*([0-9a-fA-F\s]{32,}?)\s*={2,}\1', flat):
    hx = re.sub(r'[^0-9a-fA-F]', '', m.group(2))
    if len(hx) % 2 == 0:
        blocks['eq:' + m.group(1)] = bytes.fromhex(hx)

print(f'блоков извлечено: {len(blocks)}')
for k, v in blocks.items():
    print(f'  {k:24s} {len(v):5d} байт  {v[:16].hex()}')

K32 = bytes.fromhex(AESKEY_HEX)
KEYS = {
    'cfg32': K32,
    'cfg16a': K32[:16],
    'cfg16b': K32[16:],
    'cfgascii32': AESKEY_HEX.encode()[:32],
    'cfgascii32b': AESKEY_HEX.encode()[32:],
    'rc4secret': RC4SECRET,
    'sha256(rc4secret)': hashlib.sha256(RC4SECRET).digest(),
    'md5x2(rc4secret)': hashlib.md5(RC4SECRET).digest() * 2,
    'sha256(cfg32)': hashlib.sha256(K32).digest(),
    'tb01+rc4': b'tb01' + RC4SECRET,
    'rc4+tb01': RC4SECRET + b'tb01',
}

def ivs(ct, tag):
    return {
        'zero': b'\x00' * 16,
        'cfg': CFG_IV,
        'ct16': ct[:16],
        'md5key': hashlib.md5(K32).digest(),
        'key16': K32[:16],
        'md5tag': hashlib.md5(tag.encode()).digest(),
        'sha_tag16': hashlib.sha256(tag.encode()).digest()[:16],
    }

hits, best = [], []
def check(pt, label):
    m = FLAG.search(pt)
    if m:
        print('!!! ФЛАГ [%s] -> %s' % (label, m.group(0).decode()))
        hits.append((label, m.group(0)))
    pr = sum(1 for c in pt if 32 <= c < 127) / max(1, len(pt))
    best.append((pr, label, pt[:60]))
    return pr

for tag, ct in blocks.items():
    short = tag.replace('b64:', '')
    # --- одиночные слои ---
    for kn, k in KEYS.items():
        if len(k) in (16, 24, 32):
            for ivn, iv in ivs(ct, short).items():
                if len(ct) % 16 == 0:
                    check(AES.new(k, AES.MODE_CBC, iv).decrypt(ct), f'{short}|cbc|{kn}|{ivn}')
                    check(AES.new(k, AES.MODE_CFB, iv, segment_size=128).decrypt(ct), f'{short}|cfb|{kn}|{ivn}')
                    check(AES.new(k, AES.MODE_OFB, iv).decrypt(ct), f'{short}|ofb|{kn}|{ivn}')
                check(AES.new(k, AES.MODE_CTR, nonce=b'', initial_value=iv).decrypt(ct), f'{short}|ctr|{kn}|{ivn}')
            if len(ct) % 16 == 0:
                check(AES.new(k, AES.MODE_ECB).decrypt(ct), f'{short}|ecb|{kn}')
        if len(k) <= 256:
            check(ARC4.new(k).decrypt(ct), f'{short}|rc4|{kn}')
        if len(k) == 32:
            for nn, nv in (('cfg12', CFG_IV[:12]), ('zero12', b'\x00' * 12), ('ct12', ct[:12])):
                check(ChaCha20.new(key=k, nonce=nv).decrypt(ct), f'{short}|chacha|{kn}|{nn}')
    # --- КОМПОЗИЦИИ: RC4 -> AES и AES -> RC4 ---
    for rkn in ('rc4secret', 'sha256(rc4secret)', 'tb01+rc4', 'rc4+tb01'):
        rk = KEYS[rkn]
        stage1 = ARC4.new(rk).decrypt(ct)
        check(stage1, f'{short}|RC4({rkn})')
        for akn in ('cfg32', 'cfg16a', 'cfg16b'):
            ak = KEYS[akn]
            for ivn, iv in ivs(stage1, short).items():
                if len(stage1) % 16 == 0:
                    check(AES.new(ak, AES.MODE_CBC, iv).decrypt(stage1), f'{short}|RC4({rkn})->CBC({akn},{ivn})')
                check(AES.new(ak, AES.MODE_CTR, nonce=b'', initial_value=iv).decrypt(stage1),
                      f'{short}|RC4({rkn})->CTR({akn},{ivn})')
    # AES -> RC4
    for akn in ('cfg32', 'cfg16a', 'cfg16b'):
        ak = KEYS[akn]
        for ivn, iv in ivs(ct, short).items():
            if len(ct) % 16 == 0:
                s1 = AES.new(ak, AES.MODE_CBC, iv).decrypt(ct)
                for rkn in ('rc4secret', 'sha256(rc4secret)'):
                    check(ARC4.new(KEYS[rkn]).decrypt(s1), f'{short}|CBC({akn},{ivn})->RC4({rkn})')
    # XOR ключами
    for kn in ('cfg32', 'rc4secret'):
        k = KEYS[kn]
        check(bytes(c ^ k[i % len(k)] for i, c in enumerate(ct)), f'{short}|xor|{kn}')

best.sort(reverse=True)
print('\n=== 15 лучших по доле печатных ===')
for pr, lbl, head in best[:15]:
    print('  %.3f %-58s %r' % (pr, lbl, head))
print('\nпроверено комбинаций:', len(best))
print('ИТОГ:', 'ФЛАГ НАЙДЕН' if hits else 'нет')
