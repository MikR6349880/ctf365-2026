#!/usr/bin/env python3
import hashlib, hmac, json, re, subprocess
from Cryptodome.Cipher import AES, ARC4
C = 'http://89.108.116.126:8104'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'
CFG = bytes.fromhex('584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10')
KEY2 = bytes.fromhex('bf175d559b2d89c719884c3db7dba5da2f3919f6e33e8f2dc509d4e60636958e')
IV = bytes.fromhex('2a51050c3f8814c0ef0bf0aad99e5337')
def post(p,o):
    return subprocess.run(['curl','-sS','-m','15','-A',UA,'-X','POST',C+p,'-H','Content-Type: application/json','-d',json.dumps(o)],capture_output=True,text=True).stdout
reg=json.loads(post('/api/register',{'bot_id':'tb01'})); ch=reg['challenge']
auth=json.loads(post('/api/auth',{'bot_id':'tb01','challenge':ch,'response':hmac.new(CFG,bytes.fromhex(ch),hashlib.sha256).hexdigest()}))
tok=auth['session_token']
data=subprocess.run(['curl','-sS','-m','20','-A',UA,C+'/api/commands','-H','Authorization: Bearer '+tok],capture_output=True).stdout
FLAG=re.compile(rb'CTF365\{[^}]{1,200}\}')
hits=[]
for off in (7,23,39,16,0):
    ct=data[off:]
    if len(ct)%16: continue
    ivs={'prev16':data[max(0,off-16):off] if off>=16 else IV,'cfg':IV,'zero':b'\x00'*16,'k2':KEY2[:16]}
    for kn,k in (('cfg',CFG),('key2',KEY2)):
        for ivn,iv in ivs.items():
            if len(iv)!=16: continue
            pt=AES.new(k,AES.MODE_CBC,iv).decrypt(ct)
            m=FLAG.search(pt); pr=sum(1 for c in pt if 32<=c<127)/len(pt)
            if m: print(f'!!! off{off} {kn}/{ivn}: {m.group(0).decode()}'); hits.append(m.group(0))
            elif pr>0.8: print(f'  текст off{off} {kn}/{ivn} {pr:.2f} {pt[:80]!r}')
print('флагов:',len(hits))
