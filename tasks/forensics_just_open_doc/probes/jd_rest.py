#!/usr/bin/env python3
import base64, hashlib, html, re, struct, zlib
from Cryptodome.Cipher import AES, ARC4

d = open('/tmp/panel2.html', encoding='utf-8', errors='replace').read()
print('════ поиск закодированного флага в панели ════')
for pat, name in [(r'Q1RG', 'base64 CTF'), (r'435446333635', 'hex CTF365'),
                  (r'CTF365', 'plain'), (r'flag', 'flag word')]:
    hits = re.findall(pat, d, re.I)
    print(f'  {name}: {len(hits)}')
# base64-блоки поменьше (не скриншот)
for m in re.finditer(r'[A-Za-z0-9+/]{40,400}={0,2}', d):
    b = m.group(0)
    if len(b) > 100000: continue
    try:
        raw = base64.b64decode(b + '=' * (-len(b) % 4))
    except Exception:
        continue
    if b'CTF365' in raw or b'flag' in raw.lower():
        print('  !!! в base64:', raw[:200])

print('\n════ остальные блоки ящика под AES/RC4 ════')
page = open('/home/kali/cases/forensics_just_open_doc/dd2/main.html', encoding='utf-8', errors='replace').read()
t = re.sub(r'<(script|style)\b.*?</\1>', ' ', page, flags=re.S | re.I)
t = html.unescape(re.sub(r'<[^>]+>', '\n', t))
flat = re.sub(r'[ \t]+', ' ', t)
blocks = {}
for m in re.finditer(r'([A-Za-z0-9_@$]{4,})(#{2,3})\s*([0-9a-fA-F\s]+?)\s*\2\s*\1', flat):
    hx = re.sub(r'[^0-9a-fA-F]', '', m.group(3))
    if len(hx) >= 16 and len(hx) % 2 == 0:
        blocks[m.group(1)] = bytes.fromhex(hx)
for m in re.finditer(r'BEGIN\${3}\s*([0-9a-fA-F\s]+?)\s*\${3}END', flat):
    hx = re.sub(r'[^0-9a-fA-F]', '', m.group(1))
    if len(hx) % 2 == 0: blocks['BEGIN$$$'] = bytes.fromhex(hx)
for m in re.finditer(r'\[([A-Za-z0-9_]+)\]\s*([A-Za-z0-9+/=\s]{20,}?)\s*\[/\1\]', flat):
    b64 = re.sub(r'\s+', '', m.group(2))
    try: blocks['b64:' + m.group(1)] = base64.b64decode(b64 + '=' * (-len(b64) % 4))
    except Exception: pass

KEY = bytes.fromhex('584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10')
IV = bytes.fromhex('2a51050c3f8814c0ef0bf0aad99e5337')
SECRET = b'TrustUs_DeadDrop_RC4_Secret_2026!'
FLAG = re.compile(rb'CTF365\{[^}]{1,200}\}')
for tag, ct in blocks.items():
    if tag == 'BRG_HEH_DAT': continue
    for kn, k in (('cfg32', KEY), ('cfg16a', KEY[:16]), ('cfg16b', KEY[16:])):
        for ivn, iv in (('cfg', IV), ('zero', b'\x00'*16), ('ct16', ct[:16])):
            body = ct[16:] if ivn == 'ct16' else ct
            if len(body) % 16 == 0:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(body)
                m = FLAG.search(pt)
                if m: print(f'!!! {tag} cbc {kn}/{ivn}: {m.group(0)}')
            pt = AES.new(k, AES.MODE_CTR, nonce=b'', initial_value=iv).decrypt(body)
            m = FLAG.search(pt)
            if m: print(f'!!! {tag} ctr {kn}/{ivn}: {m.group(0)}')
    pt = ARC4.new(SECRET).decrypt(ct)
    m = FLAG.search(pt)
    if m: print(f'!!! {tag} rc4: {m.group(0)}')
    # может, это просто текст/hex/base64 без крипто
    for dec in (lambda x: x, lambda x: base64.b64decode(x + b'=' * (-len(x) % 4))):
        try:
            v = dec(ct)
            m = FLAG.search(v)
            if m: print(f'!!! {tag} raw/b64: {m.group(0)}')
        except Exception: pass
print('готово')
