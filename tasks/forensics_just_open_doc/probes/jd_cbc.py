import struct, itertools
from Crypto.Cipher import AES

A = [0x8b84c8c5, 0xede4aef6, 0x90df84e6, 0x276a3bc3, 0x141d2726, 0x2c725907, 0x0639612d,
     0xe11d470a, 0xa5a6e8b5, 0x8ed79392, 0xb1fef5da, 0x94db84e3, 0x3535cb94, 0x1e442e77,
     0x720e001f, 0x05616772]
B = [0x8d80cf95, 0xbbe1fff3, 0xccd580ec, 0x206a36ca, 0x4e157872, 0x29200a55, 0x01646f2b, 0xb74a415e]


def dec(dwords, tail):
    raw = b''.join(struct.pack('<I', d) for d in dwords) + bytes([tail])
    return bytes(c ^ ((0xA7 + 7 * i) & 0xFF) for i, c in enumerate(raw))


ka = dec(A, 0x67)
kb = dec(B, 0x87)
print('blockA decoded:', ka)
print('blockB decoded:', kb)
keyA = bytes.fromhex(ka.decode().rstrip('\x00'))
ivB = bytes.fromhex(kb.decode().rstrip('\x00'))
print('keyA', keyA.hex(), 'ivB', ivB.hex())
key2 = bytes.fromhex('bf175d559b2d89c719884c3db7dba5da2f3919f6e33e8f2dc509d4e60636958e')
ivcfg = bytes.fromhex('2a51050c3f8814c0ef0bf0aad99e5337')
cfg = bytes.fromhex('584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10')
blob = open('/home/kali/cases/forensics_just_open_doc/c2/commands.bin', 'rb').read() if False else None
import urllib.request, json, hmac, hashlib, time
BASE = 'http://89.108.116.126:8104'


def req(method, path, body=None, headers=None):
    h = dict(headers or {})
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        h['Content-Type'] = 'application/json'
    r = urllib.request.Request(BASE + path, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(r, timeout=20) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


st, b = req('POST', '/api/register', {'bot_id': 'tb01'})
ch = json.loads(b)['challenge']
resp = hmac.new(cfg, bytes.fromhex(ch), hashlib.sha256).hexdigest()
st, b = req('POST', '/api/auth', {'bot_id': 'tb01', 'challenge': ch, 'response': resp})
tok = json.loads(b)['session_token']
st, blob = req('GET', '/api/commands', None, {'Authorization': 'Bearer ' + tok})
print('blob', st, len(blob))
open('/tmp/jd_commands.bin', 'wb').write(blob)
keys = {'keyA': keyA, 'key2': key2, 'cfg': cfg}
ivs = {'ivB': ivB, 'ivcfg': ivcfg, 'zero': bytes(16), 'prefix': blob[:16]}
for off in (0, 7, 16, 23, 39):
    ct = blob[off:]
    ct = ct[:len(ct) // 16 * 16]
    if not ct:
        continue
    for kn, ivn in itertools.product(keys, ivs):
        pt = AES.new(keys[kn], AES.MODE_CBC, iv=ivs[ivn]).decrypt(ct)
        pr = sum(32 <= c < 127 or c in (9, 10, 13) for c in pt[:64])
        tag = ''
        if pr > 50:
            tag = ' <<< PRINTABLE'
        if b'CTF365' in pt:
            tag = ' <<< FLAG'
        print(f'off={off} key={kn} iv={ivn} printable64={pr}{tag}')
        if pr > 50 or b'CTF365' in pt:
            print('   ', pt[:120])
print('DONE')
