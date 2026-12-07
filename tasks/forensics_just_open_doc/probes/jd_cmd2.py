import json, time, hmac, hashlib, urllib.request, urllib.error

BASE = 'http://89.108.116.126:8104'
CFG = bytes.fromhex('584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10')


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
resp = hmac.new(CFG, bytes.fromhex(ch), hashlib.sha256).hexdigest()
st, b = req('POST', '/api/auth', {'bot_id': 'tb01', 'challenge': ch, 'response': resp})
tok = json.loads(b)['session_token']
print('auth', st, 'token len', len(tok))
time.sleep(0.3)

cases = [
    ('GET', '/api/commands', None, {}),
    ('GET', '/api/commands', None, {'Authorization': 'Bearer ' + tok}),
    ('GET', '/api/commands', None, {'Authorization': 'Bearer ' + tok, 'Accept': 'text/plain'}),
    ('GET', '/api/commands?format=hex', None, {'Authorization': 'Bearer ' + tok}),
    ('GET', '/api/commands?encoding=hex', None, {'Authorization': 'Bearer ' + tok}),
    ('GET', '/api/commands?bot_id=tb01', None, {'Authorization': 'Bearer ' + tok}),
    ('POST', '/api/commands', {}, {'Authorization': 'Bearer ' + tok}),
    ('POST', '/api/commands', {'bot_id': 'tb01'}, {'Authorization': 'Bearer ' + tok}),
    ('POST', '/api/commands', {'bot_id': 'tb01', 'session_token': tok}, None),
]
for m, p, body, h in cases:
    st, b = req(m, p, body, h)
    printable = sum(32 <= c < 127 for c in b[:200])
    print(f'{m} {p} hdr={list(h)} -> {st} len={len(b)} printable200={printable}')
    print('   head:', b[:60].hex())
    if printable > 150:
        print('   ASCII:', b[:200])
    time.sleep(0.3)
print('DONE')
