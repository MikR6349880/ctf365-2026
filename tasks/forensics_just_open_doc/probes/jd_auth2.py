#!/usr/bin/env python3
"""Подбор формулы response: СВЕЖИЙ challenge на каждую попытку."""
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


def candidates(ch):
    chb = bytes.fromhex(ch)
    cha = ch.encode()
    return {
        'hmac(secret,chb)': hmac.new(SECRET, chb, hashlib.sha256).hexdigest(),
        'hmac(secret,cha)': hmac.new(SECRET, cha, hashlib.sha256).hexdigest(),
        'hmac(KEY,chb)': hmac.new(KEY, chb, hashlib.sha256).hexdigest(),
        'hmac(KEY,cha)': hmac.new(KEY, cha, hashlib.sha256).hexdigest(),
        'hmac(IV,chb)': hmac.new(IV, chb, hashlib.sha256).hexdigest(),
        'sha256(chb)': hashlib.sha256(chb).hexdigest(),
        'sha256(cha)': hashlib.sha256(cha).hexdigest(),
        'sha256(chb+secret)': hashlib.sha256(chb + SECRET).hexdigest(),
        'sha256(secret+chb)': hashlib.sha256(SECRET + chb).hexdigest(),
        'sha256(cha+secret)': hashlib.sha256(cha + SECRET).hexdigest(),
        'sha256(secret+cha)': hashlib.sha256(SECRET + cha).hexdigest(),
        'sha256(chb+KEY)': hashlib.sha256(chb + KEY).hexdigest(),
        'sha256(KEY+chb)': hashlib.sha256(KEY + chb).hexdigest(),
        'aes-cbc-enc(chb)': AES.new(KEY, AES.MODE_CBC, IV).encrypt(chb).hex(),
        'aes-cbc-dec(chb)': AES.new(KEY, AES.MODE_CBC, IV).decrypt(chb).hex(),
        'hmac(secret,chb)md5': hmac.new(SECRET, chb, hashlib.md5).hexdigest(),
        'sha256(chb+IV)': hashlib.sha256(chb + IV).hexdigest(),
        'sha256(IV+chb)': hashlib.sha256(IV + chb).hexdigest(),
    }

names = list(candidates('00' * 16).keys())
for name in names:
    reg = json.loads(post('/api/register', {'bot_id': 'tb01'}))
    ch = reg['challenge']
    resp = candidates(ch)[name]
    out = post('/api/auth', {'bot_id': 'tb01', 'challenge': ch, 'response': resp})
    print(f'  {name:24s} -> {out[:200]}')
    if 'error' not in out.lower():
        print('      ^^^ ПРИНЯТО')
        break
    time.sleep(0.4)
