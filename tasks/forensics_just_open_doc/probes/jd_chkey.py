#!/usr/bin/env python3
import hashlib, hmac, json, re, subprocess
from Cryptodome.Cipher import AES, ARC4, ChaCha20
C = 'http://89.108.116.126:8104'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'
CFG = bytes.fromhex('584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10')
IV = bytes.fromhex('2a51050c3f8814c0ef0bf0aad99e5337')
def post(p,o):
    return subprocess.run(['curl','-sS','-m','15','-A',UA,'-X','POST',C+p,'-H','Content-Type: application/json','-d',json.dumps(o)],capture_output=True,text=True).stdout
reg=json.loads(post('/api/register',{'bot_id':'tb01'})); ch=reg['challenge']
auth=json.loads(post('/api/auth',{'bot_id':'tb01','challenge':ch,'response':hmac.new(CFG,bytes.fromhex(ch),hashlib.sha256).hexdigest()}))
tok=auth['session_token']
d=subprocess.run(['curl','-sS','-m','20','-A',UA,C+'/api/commands','-H','Authorization: Bearer '+tok],capture_output=True).stdout
chb=bytes.fromhex(ch); tokb=bytes.fromhex(tok)
KEYS={'ch16':chb,'ch32':chb*2,'sha256(ch)':hashlib.sha256(chb).digest(),
      'sha256(cha)':hashlib.sha256(ch.encode()).digest(),'tok32':tokb,
      'sha256(tok)':hashlib.sha256(tokb).digest(),'hmac(cfg,ch)':hmac.new(CFG,chb,hashlib.sha256).digest()}
FLAG=re.compile(rb'CTF365\{[^}]{1,200}\}')
hits=[]
for kn,k in KEYS.items():
    for ivn,iv in (('cfg',IV),('zero',b'\x00'*16),('p16',d[:16]),('ch',chb)):
        body=d[16:] if ivn=='p16' else d
        if len(k) in (16,24,32):
            if len(body)%16==0:
                pt=AES.new(k,AES.MODE_CBC,iv).decrypt(body)
                m=FLAG.search(pt)
                if m: print('!!! cbc',kn,ivn,m.group(0).decode()); hits.append(m.group(0))
            pt=AES.new(k,AES.MODE_CTR,nonce=b'',initial_value=iv).decrypt(body)
            m=FLAG.search(pt)
            if m: print('!!! ctr',kn,ivn,m.group(0).decode()); hits.append(m.group(0))
    pt=ARC4.new(k).decrypt(d)
    m=FLAG.search(pt)
    if m: print('!!! rc4',kn,m.group(0).decode()); hits.append(m.group(0))
print('флагов:',len(hits))
