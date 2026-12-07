#!/usr/bin/env python3
import html
import re
import base64
import hashlib
from Cryptodome.Cipher import AES, ChaCha20
from Cryptodome.Cipher import ARC4

d = open('/home/kali/cases/forensics_just_open_doc/dd/profile.html', encoding='utf-8', errors='replace').read()
t = re.sub(r'<(script|style)\b.*?</\1>', ' ', d, flags=re.S | re.I)
t = re.sub(r'<[^>]+>', '\n', t)
t = html.unescape(t)
flat = re.sub(r'\s+', ' ', t)
blocks = {}
for m in re.finditer(r'([A-Za-z0-9_@#]{4,})(#{2,3})\s*([0-9a-fA-F ]+?)\s*\2\s*\1', flat):
    hx = re.sub(r'[^0-9a-fA-F]', '', m.group(3))
    if len(hx) % 2 == 0 and len(hx) >= 16:
        blocks[m.group(1)] = bytes.fromhex(hx)
for m in re.finditer(r'HRT_GB_STAGE(#+)\s*([0-9a-fA-F ]+?)\s*\1HRT_GB_STAGE', flat):
    blocks['HRT_GB_STAGE'] = bytes.fromhex(re.sub(r'[^0-9a-fA-F]', '', m.group(2)))
for m in re.finditer(r'BEGIN\$\$\$\s*([0-9a-fA-F ]+?)\s*\$\$\$END', flat):
    blocks['BEGIN$$$'] = bytes.fromhex(re.sub(r'[^0-9a-fA-F]', '', m.group(1)))
for m in re.finditer(r'\[([A-Za-z0-9_]+)\]([A-Za-z0-9+/=]{20,})\[/\1\]', flat):
    try:
        blocks['[' + m.group(1) + ']'] = base64.b64decode(m.group(2) + '=' * (-len(m.group(2)) % 4))
    except Exception:
        pass

RC4KEY = b'TrustUs_DeadDrop_RC4_Secret_2026!'
IV = bytes.fromhex('2a51050c3f8814c0ef0bf0aad99e5337')
FLAG = re.compile(rb'CTF365\{[^}]{1,200}\}')
best = []
found = []
for tag, ct in blocks.items():
    ckeys = {
        'sha256(tag)': hashlib.sha256(tag.encode()).digest(),
        'md5x2(tag)': hashlib.md5(tag.encode()).digest() + hashlib.md5(tag.encode()).digest(),
        'sha256(tag+rc4key)': hashlib.sha256(tag.encode() + RC4KEY).digest(),
        'sha256(rc4key+tag)': hashlib.sha256(RC4KEY + tag.encode()).digest(),
    }
    for kn, k in ckeys.items():
        for ivn, iv in (('cfg', IV), ('md5tag', hashlib.md5(tag.encode()).digest()),
                        ('zero', b'\x00' * 16), ('sha_tag16', hashlib.sha256(tag.encode()).digest()[:16])):
            if len(ct) % 16 == 0:
                pt = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
                lbl = '%s / cbc/%s/%s' % (tag, kn, ivn)
                m = FLAG.search(pt)
                if m:
                    print('!!! ФЛАГ [%s] -> %s' % (lbl, m.group(0).decode())); found.append(m)
                pr = sum(1 for c in pt if 32 <= c < 127) / max(1, len(pt))
                best.append((pr, lbl, pt[:70]))
            pt = AES.new(k, AES.MODE_CTR, nonce=b'', initial_value=iv).decrypt(ct)
            lbl = '%s / ctr/%s/%s' % (tag, kn, ivn)
            m = FLAG.search(pt)
            if m:
                print('!!! ФЛАГ [%s] -> %s' % (lbl, m.group(0).decode())); found.append(m)
            pr = sum(1 for c in pt if 32 <= c < 127) / max(1, len(pt))
            best.append((pr, lbl, pt[:70]))
            pt = ChaCha20.new(key=k, nonce=iv[:12]).decrypt(ct)
            lbl = '%s / chacha/%s/%s' % (tag, kn, ivn)
            m = FLAG.search(pt)
            if m:
                print('!!! ФЛАГ [%s] -> %s' % (lbl, m.group(0).decode())); found.append(m)
            pr = sum(1 for c in pt if 32 <= c < 127) / max(1, len(pt))
            best.append((pr, lbl, pt[:70]))
    for kn, kk in (('sha256(tag)', hashlib.sha256(tag.encode()).digest()),
                   ('md5(tag)', hashlib.md5(tag.encode()).digest()),
                   ('tag+rc4key', tag.encode() + RC4KEY)):
        pt = ARC4.new(kk).decrypt(ct)
        lbl = '%s / rc4/%s' % (tag, kn)
        m = FLAG.search(pt)
        if m:
            print('!!! ФЛАГ [%s] -> %s' % (lbl, m.group(0).decode())); found.append(m)
        pr = sum(1 for c in pt if 32 <= c < 127) / max(1, len(pt))
        best.append((pr, lbl, pt[:70]))

best.sort(reverse=True)
print('\n=== 12 лучших ===')
for pr, lbl, head in best[:12]:
    print('  %.2f %-42s %r' % (pr, lbl, head))
print('\nИТОГО:', 'ЕСТЬ' if found else 'нет')
