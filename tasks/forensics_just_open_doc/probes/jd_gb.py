#!/usr/bin/env python3
import base64, hashlib, html, re
from Cryptodome.Cipher import AES, ARC4, ChaCha20

page = open('/home/kali/cases/forensics_just_open_doc/dd2/main.html', encoding='utf-8', errors='replace').read()
t = re.sub(r'<(script|style)\b.*?</\1>', ' ', page, flags=re.S | re.I)
t = html.unescape(re.sub(r'<[^>]+>', '\n', t))
flat = re.sub(r'[ \t]+', ' ', t)
blocks = {}
for m in re.finditer(r'([A-Za-z0-9_@$]{4,})(#{2,3})\s*([0-9a-fA-F\s]+?)\s*\2\s*\1', flat):
    hx = re.sub(r'[^0-9a-fA-F]', '', m.group(3))
    if len(hx) >= 16 and len(hx) % 2 == 0: blocks[m.group(1)] = bytes.fromhex(hx)
for m in re.finditer(r'BEGIN\${3}\s*([0-9a-fA-F\s]+?)\s*\${3}END', flat):
    hx = re.sub(r'[^0-9a-fA-F]', '', m.group(1))
    if len(hx) % 2 == 0: blocks['BEGIN$$$'] = bytes.fromhex(hx)
for m in re.finditer(r'\[([A-Za-z0-9_]+)\]\s*([A-Za-z0-9+/=\s]{20,}?)\s*\[/\1\]', flat):
    b64 = re.sub(r'\s+', '', m.group(2))
    try: blocks['b64:' + m.group(1)] = base64.b64decode(b64 + '=' * (-len(b64) % 4))
    except Exception: pass

GB = bytes.fromhex('112233445566778899aabbccddeeff00')
CFG = bytes.fromhex('584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10')
IV = bytes.fromhex('2a51050c3f8814c0ef0bf0aad99e5337')
SECRET = b'TrustUs_DeadDrop_RC4_Secret_2026!'
FLAG = re.compile(rb'CTF365\{[^}]{1,200}\}')
KEYS = {'GB16': GB, 'GB32': GB*2, 'cfg32': CFG, 'secret': SECRET,
        'sha256(GB)': hashlib.sha256(GB).digest(), 'md5x2(GB)': hashlib.md5(GB).digest()*2}
hits = []
for tag, ct in blocks.items():
    for kn, k in KEYS.items():
        pt = ARC4.new(k).decrypt(ct)
        m = FLAG.search(pt)
        if m: print(f'!!! {tag} rc4/{kn}: {m.group(0).decode()}'); hits.append(m.group(0))
        if len(k) in (16,24,32):
            for ivn, iv in (('cfg', IV), ('zero', b'\x00'*16), ('GB', GB), ('ct', ct[:16])):
                body = ct[16:] if ivn == 'ct' else ct
                if len(body) % 16 == 0:
                    p = AES.new(k, AES.MODE_CBC, iv).decrypt(body)
                    m = FLAG.search(p)
                    if m: print(f'!!! {tag} cbc/{kn}/{ivn}: {m.group(0).decode()}'); hits.append(m.group(0))
                p = AES.new(k, AES.MODE_CTR, nonce=b'', initial_value=iv).decrypt(body)
                m = FLAG.search(p)
                if m: print(f'!!! {tag} ctr/{kn}/{ivn}: {m.group(0).decode()}'); hits.append(m.group(0))
        # XOR
        p = bytes(c ^ k[i % len(k)] for i, c in enumerate(ct))
        m = FLAG.search(p)
        if m: print(f'!!! {tag} xor/{kn}: {m.group(0).decode()}'); hits.append(m.group(0))
print('флагов:', len(hits))
for f in dict.fromkeys(hits): print(f.decode())
# и просто печать по блокам после RC4 с GB
for tag, ct in blocks.items():
    pt = ARC4.new(GB).decrypt(ct)
    pr = sum(1 for c in pt if 32 <= c < 127)/max(1,len(pt))
    print(f'  {tag:20s} rc4/GB16 печать={pr:.2f} {pt[:40]!r}')
