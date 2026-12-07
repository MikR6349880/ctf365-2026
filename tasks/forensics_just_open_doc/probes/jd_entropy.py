#!/usr/bin/env python3
import collections, hashlib, hmac, json, math, re, subprocess
from Cryptodome.Cipher import ARC4
C = 'http://89.108.116.126:8104'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'
CFG = bytes.fromhex('584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10')
KEY2 = bytes.fromhex('bf175d559b2d89c719884c3db7dba5da2f3919f6e33e8f2dc509d4e60636958e')
SECRET = b'TrustUs_DeadDrop_RC4_Secret_2026!'
def post(p,o):
    return subprocess.run(['curl','-sS','-m','15','-A',UA,'-X','POST',C+p,'-H','Content-Type: application/json','-d',json.dumps(o)],capture_output=True,text=True).stdout
reg=json.loads(post('/api/register',{'bot_id':'tb01'})); ch=reg['challenge']
auth=json.loads(post('/api/auth',{'bot_id':'tb01','challenge':ch,'response':hmac.new(CFG,bytes.fromhex(ch),hashlib.sha256).hexdigest()}))
tok=auth['session_token']
d=subprocess.run(['curl','-sS','-m','20','-A',UA,C+'/api/commands','-H','Authorization: Bearer '+tok],capture_output=True).stdout
cnt=collections.Counter(d); n=len(d)
H=-sum((c/n)*math.log2(c/n) for c in cnt.values())
print('энтропия:', round(H,3), 'бит/байт (8=случайный/шифр)')
print('magic:', d[:8].hex())
for name,sig in [('PNG',b'\x89PNG'),('ZIP',b'PK\x03\x04'),('GZIP',b'\x1f\x8b'),('PDF',b'%PDF'),('JSON',b'{')]:
    if d.startswith(sig): print('контейнер:', name)
FLAG=re.compile(rb'CTF365\{[^}]{1,200}\}')
for kn,k in (('cfg',CFG),('key2',KEY2),('secret',SECRET)):
    p=bytes(c ^ k[i%len(k)] for i,c in enumerate(d))
    m=FLAG.search(p)
    pr=sum(1 for c in p if 32<=c<127)/n
    print(f'xor {kn}: печать={pr:.2f}', ('ФЛАГ '+m.group(0).decode()) if m else p[:24].hex())
# single-byte xor
for k in range(256):
    p=bytes(c^k for c in d)
    if b'CTF365' in p: print('!!! single-xor', hex(k), p[p.find(b'CTF365'):p.find(b'}')+1])
print('готово')
