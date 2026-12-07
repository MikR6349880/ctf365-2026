#!/usr/bin/env python3
import hashlib, hmac, json, subprocess
from Cryptodome.Cipher import AES, ARC4
C = 'http://89.108.116.126:8104'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'
KEY = bytes.fromhex('584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10')
IV = bytes.fromhex('2a51050c3f8814c0ef0bf0aad99e5337')

def post(p, o):
    return subprocess.run(['curl','-sS','-m','15','-A',UA,'-X','POST',C+p,'-H','Content-Type: application/json','-d',json.dumps(o)],capture_output=True,text=True).stdout
reg = json.loads(post('/api/register',{'bot_id':'tb01'})); ch = reg['challenge']
auth = json.loads(post('/api/auth',{'bot_id':'tb01','challenge':ch,'response':hmac.new(KEY,bytes.fromhex(ch),hashlib.sha256).hexdigest()}))
tok = auth['session_token']
def get():
    return subprocess.run(['curl','-sS','-m','20','-A',UA,C+'/api/commands','-H','Authorization: Bearer '+tok],capture_output=True).stdout
a, b = get(), get()
print('длины:', len(a), len(b))
print('первые16 равны:', a[:16]==b[:16])
print('хвост[16:] равен:', a[16:]==b[16:])
print('весь равен:', a==b)
# если хвост одинаков — decrypt
if a[16:]==b[16:]:
    ct = a[16:]
    print('ct len', len(ct), '%16 =', len(ct)%16)
    for kn,k in (('cfg',KEY),('cfg16a',KEY[:16]),('cfg16b',KEY[16:])):
        for ivn,iv in (('prefix',a[:16]),('cfg',IV),('zero',b'\x00'*16)):
            if len(ct)%16==0:
                pt = AES.new(k,AES.MODE_CBC,iv).decrypt(ct)
                pr = sum(1 for c in pt if 32<=c<127)/len(pt)
                print(f'cbc {kn}/{ivn} печать={pr:.2f} {pt[:60]!r}')
                if b'CTF365' in pt: print('!!! ФЛАГ', pt[pt.find(b'CTF365'):pt.find(b'}')+1])
else:
    print('хвосты различаются -> случайный payload целиком (возможно декорация)')
    print('a[16:48]', a[16:48].hex())
    print('b[16:48]', b[16:48].hex())
