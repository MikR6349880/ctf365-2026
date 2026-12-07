#!/usr/bin/env python3
import hashlib, hmac, json, re, subprocess
from Cryptodome.Cipher import AES, ARC4, ChaCha20

# immediates-блок ключа командного канала (FUN_18000d3f0, ~12392)
dwords = [0x8b84c8c5,0xede4aef6,0x90df84e6,0x276a3bc3,0x141d2726,0x2c725907,0x0639612d,
          0xe11d470a,0xa5a6e8b5,0x8ed79392,0xb1fef5da,0x94db84e3,0x3535cb94,0x1e442e77,
          0x720e001f,0x05616772]
last = 0x67
b = b''.join(x.to_bytes(4,'little') for x in dwords) + bytes([last])
keyhex = bytes(c ^ ((0xA7 + 7*i) & 0xFF) for i,c in enumerate(b)).split(b'\x00')[0].decode()
print('key hex:', keyhex, len(keyhex))
KEY2 = bytes.fromhex(keyhex)
CFG = bytes.fromhex('584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10')
IV = bytes.fromhex('2a51050c3f8814c0ef0bf0aad99e5337')

C = 'http://89.108.116.126:8104'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'
def post(p,o):
    return subprocess.run(['curl','-sS','-m','15','-A',UA,'-X','POST',C+p,'-H','Content-Type: application/json','-d',json.dumps(o)],capture_output=True,text=True).stdout
reg = json.loads(post('/api/register',{'bot_id':'tb01'})); ch=reg['challenge']
auth = json.loads(post('/api/auth',{'bot_id':'tb01','challenge':ch,'response':hmac.new(CFG,bytes.fromhex(ch),hashlib.sha256).hexdigest()}))
tok = auth['session_token']
data = subprocess.run(['curl','-sS','-m','20','-A',UA,C+'/api/commands','-H','Authorization: Bearer '+tok],capture_output=True).stdout
print('payload', len(data))
FLAG = re.compile(rb'CTF365\{[^}]{1,200}\}')
hits=[]
for kn,k in (('key2',KEY2),('cfg',CFG)):
    for ivn,iv in (('prefix',data[:16]),('cfg',IV),('zero',b'\x00'*16)):
        body = data[16:] if ivn=='prefix' else data
        for trim in range(0,16):
            bb = body[:len(body)-trim] if trim else body
            if len(bb)%16 or not bb: continue
            pt = AES.new(k,AES.MODE_CBC,iv).decrypt(bb)
            m = FLAG.search(pt)
            pr = sum(1 for c in pt if 32<=c<127)/len(pt)
            if m: print(f'!!! cbc {kn}/{ivn} trim{trim}: {m.group(0).decode()}'); hits.append(m.group(0))
            elif pr>0.8: print(f'  текст cbc {kn}/{ivn} trim{trim} {pr:.2f} {pt[:80]!r}')
            break
        pt = AES.new(k,AES.MODE_CTR,nonce=b'',initial_value=iv).decrypt(body)
        m = FLAG.search(pt)
        if m: print(f'!!! ctr {kn}/{ivn}: {m.group(0).decode()}'); hits.append(m.group(0))
        elif sum(1 for c in pt if 32<=c<127)/len(pt)>0.8: print(f'  текст ctr {kn}/{ivn} {pt[:80]!r}')
    pt = ARC4.new(k).decrypt(data)
    m = FLAG.search(pt)
    if m: print(f'!!! rc4 {kn}: {m.group(0).decode()}'); hits.append(m.group(0))
print('флагов:', len(hits))
for f in dict.fromkeys(hits): print(f.decode())
