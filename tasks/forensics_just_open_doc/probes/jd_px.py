#!/usr/bin/env python3
import struct, zlib, re
d = open('/home/kali/cases/forensics_just_open_doc/dd2/out/BRG_HEH_DAT_secret.bin','rb').read()
i=8; idat=b''
while i+8<=len(d):
    ln=struct.unpack('>I',d[i:i+4])[0]; typ=d[i+4:i+8]; data=d[i+8:i+8+ln]
    if typ==b'IHDR': w,h,bd,ct,_,_,_=struct.unpack('>IIBBBBB',data)
    if typ==b'IDAT': idat+=data
    i+=12+ln
raw=zlib.decompress(idat)
stride=w*3; out=bytearray(); prev=bytearray(stride); pos=0
for y in range(h):
    f=raw[pos]; pos+=1
    line=bytearray(raw[pos:pos+stride]); pos+=stride
    if f==1:
        for x in range(3,stride): line[x]=(line[x]+line[x-3])&255
    elif f==2:
        for x in range(stride): line[x]=(line[x]+prev[x])&255
    elif f==3:
        for x in range(stride):
            a=line[x-3] if x>=3 else 0
            line[x]=(line[x]+((a+prev[x])>>1))&255
    elif f==4:
        for x in range(stride):
            a=line[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
            p=a+b-c; pa,pb,pc=abs(p-a),abs(p-b),abs(p-c)
            pr=a if (pa<=pb and pa<=pc) else (b if pb<=pc else c)
            line[x]=(line[x]+pr)&255
    out+=line; prev=line
px=bytes(out)
print('пиксели, hex построчно:')
for y in range(h):
    row=px[y*stride:(y+1)*stride]
    print(' ', ' '.join('%02x'%c for c in row))
print('\nкак ASCII (все байты):')
print(''.join(chr(c) if 32<=c<127 else '.' for c in px))
print('\nдоля печатных:', sum(1 for c in px if 32<=c<127)/len(px))
print('\nуникальные значения:', sorted(set(px))[:40], '... всего', len(set(px)))
m=re.search(rb'CTF365\{[^}]{1,200}\}', px)
print('флаг в сырых пикселях:', m.group(0).decode() if m else 'нет')
# может, каждый пиксель = символ по модулю?
for mod in (256,128,64,32):
    s=bytes((c%mod) for c in px)
    mm=re.search(rb'CTF365\{[^}]{1,200}\}', s)
    if mm: print('!!! mod',mod,mm.group(0))
# XOR с常量
for k in range(256):
    s=bytes(c^k for c in px)
    if b'CTF365' in s:
        print('!!! XOR',hex(k), s[:80])
