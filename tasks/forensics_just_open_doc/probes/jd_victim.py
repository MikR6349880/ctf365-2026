#!/usr/bin/env python3
import hashlib, hmac, json, re, subprocess, time
C = 'http://89.108.116.126:8104'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'
KEY = bytes.fromhex('584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10')
FLAG = re.compile(r'CTF365\{[^}]{1,200}\}')

def req(method, path, obj=None, follow=False):
    cmd = ['curl', '-sS', '-m', '20', '-A', UA, '-X', method, C + path, '-H', 'Accept: application/json,*/*']
    if follow: cmd.append('-L')
    if obj is not None:
        cmd += ['-H', 'Content-Type: application/json', '-d', json.dumps(obj)]
    return subprocess.run(cmd, capture_output=True, text=True).stdout

reg = json.loads(req('POST', '/api/register', {'bot_id': 'tb01'}))
ch = reg['challenge']
resp = hmac.new(KEY, bytes.fromhex(ch), hashlib.sha256).hexdigest()
auth = json.loads(req('POST', '/api/auth', {'bot_id': 'tb01', 'challenge': ch, 'response': resp}))
panel = auth['operator_panel']
tok = auth['session_token']

out = req('GET', panel + '/victim/tb01', follow=True)
print('════ панель жертвы tb01 ════')
print(out[:4000])
for m in FLAG.finditer(out):
    print('\n!!! ФЛАГ:', m.group(0))
open('/tmp/panel.html', 'w', encoding='utf-8').write(out)

# другие bot_id и разделы панели
for p in [panel, panel + '/victim', panel + '/victims', panel + '/flag', panel + '/config']:
    o = req('GET', p, follow=True)
    hits = FLAG.findall(o)
    print(f'\n════ {p} ════ длина {len(o)} флаги {hits}')
    if hits:
        for h in hits: print('!!! ФЛАГ:', h)
    time.sleep(0.4)
