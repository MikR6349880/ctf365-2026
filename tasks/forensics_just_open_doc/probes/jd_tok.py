#!/usr/bin/env python3
import hashlib, hmac, json, re, subprocess
from Cryptodome.Cipher import AES, ARC4

C = 'http://89.108.116.126:8104'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'
CFG = bytes.fromhex('584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10')
IV = bytes.fromhex('2a51050c3f8814c0ef0bf0aad99e5337')
FLAG = re.compile(rb'CTF365\{[^}]{1,200}\}')

def post(path, obj):
    return subprocess.run(['curl','-sS','-m','15','-A',UA,'-X','POST',C+path,
        '-H','Content-Type: application/json','-d',json.dumps(obj)],
        capture_output=True, text=True).stdout

reg = json.loads(post('/api/register', {'bot_id':'tb01'}))
ch = reg['challenge']
auth = json.loads(post('/api/auth', {'bot_id':'tb01','challenge':ch,
        'response': hmac.new(CFG, bytes.fromhex(ch), hashlib.sha256).hexdigest()}))
tok = auth['session_token']
data = subprocess.run(['curl','-sS','-m','20','-A',UA,C+'/api/commands',
        '-H','Authorization: Bearer '+tok], capture_output=True).stdout
print('payload', len(data), 'байт; token', tok[:16], '...')

KEYS = {'token32': bytes.fromhex(tok), 'cfg32': CFG,
        'sha256(token)': hashlib.sha256(tok.encode()).digest(),
        'sha256(tokenbytes)': hashlib.sha256(bytes.fromhex(tok)).digest(),
        'hmac(cfg,token)': hmac.new(CFG, tok.encode(), hashlib.sha256).digest()}
hits = []
for kn, k in KEYS.items():
    for ivn, iv in (('cfg', IV), ('zero', b'\x00'*16), ('p16', data[:16]), ('tok16', bytes.fromhex(tok)[:16])):
        body = data[16:] if ivn == 'p16' else data
        for trim in range(0, 16):
            b = body[:len(body)-trim] if trim else body
            if len(b) % 16 or not b: continue
            pt = AES.new(k, AES.MODE_CBC, iv).decrypt(b)
            m = FLAG.search(pt)
            pr = sum(1 for c in pt if 32 <= c < 127)/max(1,len(pt))
            if m:
                print(f'!!! ФЛАГ cbc {kn}/{ivn} trim={trim}: {m.group(0).decode()}'); hits.append(m.group(0))
            elif pr > 0.8:
                print(f'  текст cbc {kn}/{ivn} trim={trim} {pr:.2f}: {pt[:100]!r}')
            break
        pt = AES.new(k, AES.MODE_CTR, nonce=b'', initial_value=iv).decrypt(body)
        m = FLAG.search(pt)
        if m: print(f'!!! ФЛАГ ctr {kn}/{ivn}: {m.group(0).decode()}'); hits.append(m.group(0))
    pt = ARC4.new(k).decrypt(data)
    m = FLAG.search(pt)
    if m: print(f'!!! ФЛАГ rc4 {kn}: {m.group(0).decode()}'); hits.append(m.group(0))
print('флагов:', len(hits))
for f in dict.fromkeys(hits): print(f.decode())
