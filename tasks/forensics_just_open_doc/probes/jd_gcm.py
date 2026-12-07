#!/usr/bin/env python3
import hashlib, hmac, json, re, subprocess
from Cryptodome.Cipher import AES
C = 'http://89.108.116.126:8104'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'
CFG = bytes.fromhex('584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10')
KEY2 = bytes.fromhex('bf175d559b2d89c719884c3db7dba5da2f3919f6e33e8f2dc509d4e60636958e')
IV = bytes.fromhex('2a51050c3f8814c0ef0bf0aad99e5337')
def post(p,o):
    return subprocess.run(['curl','-sS','-m','15','-A',UA,'-X','POST',C+p,'-H','Content-Type: application/json','-d',json.dumps(o)],capture_output=True,text=True).stdout
reg = json.loads(post('/api/register',{'bot_id':'tb01'})); ch=reg['challenge']
auth = json.loads(post('/api/auth',{'bot_id':'tb01','challenge':ch,'response':hmac.new(CFG,bytes.fromhex(ch),hashlib.sha256).hexdigest()}))
tok=auth['session_token']
data = subprocess.run(['curl','-sS','-m','20','-A',UA,C+'/api/commands','-H','Authorization: Bearer '+tok],capture_output=True).stdout
FLAG = re.compile(rb'CTF365\{[^}]{1,200}\}')
hits=[]
for kn,k in (('cfg',CFG),('key2',KEY2)):
    for nl in (12,16):
        for taglen in (16,):
            nonce = data[:nl]; tag = data[-taglen:]; ct = data[nl:-taglen]
            try:
                pt = AES.new(k,AES.MODE_GCM,nonce=nonce).decrypt_and_verify(ct,tag)
                print(f'!!! GCM {kn} nonce{nl}: {pt[:200]!r}')
                m=FLAG.search(pt)
                if m: print('ФЛАГ:', m.group(0).decode()); hits.append(m.group(0))
            except Exception as e:
                pass
            # без проверки тега
            pt = AES.new(k,AES.MODE_GCM,nonce=nonce).decrypt(ct)
            pr = sum(1 for c in pt if 32<=c<127)/max(1,len(pt))
            if pr>0.8: print(f'  текст GCM {kn} nonce{nl} {pr:.2f} {pt[:80]!r}')
            m=FLAG.search(pt)
            if m: print('!!! ФЛАГ:', m.group(0).decode()); hits.append(m.group(0))
    # CTR с nonce=prefix12
    pt = AES.new(k,AES.MODE_CTR,nonce=data[:12]).decrypt(data[12:])
    m=FLAG.search(pt)
    if m: print('!!! ctr12', kn, m.group(0).decode()); hits.append(m.group(0))
print('флагов:', len(hits))
