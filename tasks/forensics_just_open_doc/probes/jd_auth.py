#!/usr/bin/env python3
"""Подбор формулы response для /api/auth по ключам конфигурации C2."""
import hashlib, hmac, json, subprocess, time
from Cryptodome.Cipher import AES

C = 'http://89.108.116.126:8104'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'
KEY = bytes.fromhex('584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10')
IV = bytes.fromhex('2a51050c3f8814c0ef0bf0aad99e5337')
SECRET = b'TrustUs_DeadDrop_RC4_Secret_2026!'


def post(path, obj):
    r = subprocess.run(['curl', '-sS', '-m', '15', '-A', UA, '-X', 'POST', C + path,
                        '-H', 'Content-Type: application/json', '-H', 'Accept: application/json,*/*',
                        '-d', json.dumps(obj)], capture_output=True, text=True)
    return r.stdout.strip()


reg = json.loads(post('/api/register', {'bot_id': 'tb01'}))
ch = reg['challenge']
print('challenge:', ch)
chb = bytes.fromhex(ch)
cha = ch.encode()

cands = {}
cands['aes-cbc-enc(chb)'] = AES.new(KEY, AES.MODE_CBC, IV).encrypt(chb).hex()
cands['aes-cbc-dec(chb)'] = AES.new(KEY, AES.MODE_CBC, IV).decrypt(chb).hex()
pad = cha + b'\x00' * (16 - len(cha) % 16) if len(cha) % 16 else cha
cands['aes-cbc-enc(cha padded)'] = AES.new(KEY, AES.MODE_CBC, IV).encrypt(pad).hex()
cands['sha256(chb)'] = hashlib.sha256(chb).hexdigest()
cands['sha256(cha)'] = hashlib.sha256(cha).hexdigest()
cands['sha256(chb+secret)'] = hashlib.sha256(chb + SECRET).hexdigest()
cands['sha256(secret+chb)'] = hashlib.sha256(SECRET + chb).hexdigest()
cands['sha256(cha+secret)'] = hashlib.sha256(cha + SECRET).hexdigest()
cands['sha256(secret+cha)'] = hashlib.sha256(SECRET + cha).hexdigest()
cands['hmac(secret,chb)'] = hmac.new(SECRET, chb, hashlib.sha256).hexdigest()
cands['hmac(secret,cha)'] = hmac.new(SECRET, cha, hashlib.sha256).hexdigest()
cands['hmac(KEY,chb)'] = hmac.new(KEY, chb, hashlib.sha256).hexdigest()
cands['sha256(chb+KEY)'] = hashlib.sha256(chb + KEY).hexdigest()
cands['sha256(KEY+chb)'] = hashlib.sha256(KEY + chb).hexdigest()
cands['md5(chb)x2'] = (hashlib.md5(chb).digest() * 2).hex()
cands['aes-cbc-enc(chb) upper'] = AES.new(KEY, AES.MODE_CBC, IV).encrypt(chb).hex().upper()

for name, resp in cands.items():
    out = post('/api/auth', {'bot_id': 'tb01', 'challenge': ch, 'response': resp})
    print(f'  {name:28s} -> {out[:160]}')
    if 'error' not in out.lower() and out:
        print('      ^^^ ВОЗМОЖНО ПРИНЯТО')
    time.sleep(0.4)
