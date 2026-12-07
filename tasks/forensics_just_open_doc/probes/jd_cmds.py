#!/usr/bin/env python3
"""GET /api/commands -> бинарный payload -> дешифровка ключами конфигурации."""
import hashlib, hmac, json, re, subprocess
from Cryptodome.Cipher import AES, ARC4, ChaCha20

C = 'http://89.108.116.126:8104'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'
KEY = bytes.fromhex('584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10')
IV = bytes.fromhex('2a51050c3f8814c0ef0bf0aad99e5337')
SECRET = b'TrustUs_DeadDrop_RC4_Secret_2026!'
FLAG = re.compile(rb'CTF365\{[^}]{1,200}\}')

def raw(path, token=None):
    cmd = ['curl', '-sS', '-m', '20', '-A', UA, C + path]
    if token: cmd += ['-H', 'Authorization: Bearer ' + token]
    return subprocess.run(cmd, capture_output=True).stdout

reg = json.loads(raw('/api/register').decode() if False else
                 subprocess.run(['curl','-sS','-m','15','-A',UA,'-X','POST',C+'/api/register',
                                 '-H','Content-Type: application/json','-d','{"bot_id":"tb01"}'],
                                capture_output=True, text=True).stdout)
ch = reg['challenge']
auth = json.loads(subprocess.run(['curl','-sS','-m','15','-A',UA,'-X','POST',C+'/api/auth',
        '-H','Content-Type: application/json',
        '-d', json.dumps({'bot_id':'tb01','challenge':ch,
             'response': hmac.new(KEY, bytes.fromhex(ch), hashlib.sha256).hexdigest()})],
        capture_output=True, text=True).stdout)
tok = auth['session_token']

data = raw('/api/commands', token=tok)
print('payload:', len(data), 'байт')
print('hex начало:', data[:48].hex())
open('/tmp/commands.bin', 'wb').write(data)

hits = []
def check(pt, label):
    m = FLAG.search(pt)
    if m:
        print(f'!!! ФЛАГ [{label}]: {m.group(0).decode()}')
        hits.append(m.group(0))
    pr = sum(1 for c in pt if 32 <= c < 127) / max(1, len(pt))
    if pr > 0.8:
        print(f'  текст [{label}] печать={pr:.2f}: {pt[:120]!r}')
    return pr

for kn, k in (('cfg32', KEY), ('cfg16a', KEY[:16]), ('cfg16b', KEY[16:]),
              ('sha256(secret)', hashlib.sha256(SECRET).digest())):
    for ivn, iv in (('cfg', IV), ('zero', b'\x00'*16), ('first16', data[:16]), ('md5key', hashlib.md5(KEY).digest())):
        body = data[16:] if ivn == 'first16' else data
        if len(body) % 16 == 0 and len(k) in (16,24,32):
            check(AES.new(k, AES.MODE_CBC, iv).decrypt(body), f'cbc/{kn}/{ivn}')
        if len(k) in (16,24,32):
            check(AES.new(k, AES.MODE_CTR, nonce=b'', initial_value=iv).decrypt(body), f'ctr/{kn}/{ivn}')
            check(AES.new(k, AES.MODE_CFB, iv, segment_size=128).decrypt(body), f'cfb/{kn}/{ivn}')
            check(AES.new(k, AES.MODE_OFB, iv).decrypt(body), f'ofb/{kn}/{ivn}')
    check(ARC4.new(k).decrypt(data), f'rc4/{kn}')
check(ARC4.new(SECRET).decrypt(data), 'rc4/secret')
if len(KEY) == 32:
    for nn, nv in (('cfg12', IV[:12]), ('zero', b'\x00'*12), ('first12', data[:12])):
        check(ChaCha20.new(key=KEY, nonce=nv).decrypt(data), f'chacha/{nn}')
print('\nфлагов:', len(hits))
for f in dict.fromkeys(hits): print(f.decode())
