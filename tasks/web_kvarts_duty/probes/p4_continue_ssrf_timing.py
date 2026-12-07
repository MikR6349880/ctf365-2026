#!/usr/bin/env python3
# Дифференциал v2: если терминал ходит по continue, немаршрутизируемый адрес
# даст задержку на таймаут соединения (или ошибку). Refused/DNS-fail слишком быстры.
import json, re, time, urllib.request, urllib.error, urllib.parse

BASE = 'http://89.108.127.99:8099'
REF = 'INC-2610-047'
OUT = '/media/sf_SharedForVM/out/quartz_diff2.log'
log = open(OUT, 'w', buffering=1)
say = lambda *a: log.write(' '.join(str(x) for x in a) + '\n')


def call(path, obj=None, method='POST', timeout=10):
    body = json.dumps(obj).encode() if obj is not None else None
    r = urllib.request.Request(BASE + path, data=body, method=method,
                               headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            return resp.status, resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')
    except Exception as e:
        return 0, type(e).__name__


def run(label, cont):
    url = '/staff/auth?continue=' + urllib.parse.quote(cont, safe='')
    rid = None
    for _ in range(80):
        c, t = call('/api/reviews', {'reference': REF, 'url': url})
        if c == 202:
            rid = re.search(r'[0-9a-f]{8}-[0-9a-f-]{27}', t).group(0)
            break
        time.sleep(4)
    if not rid:
        say(label, 'нет слота')
        return
    t0 = time.time()
    marks = {}
    for _ in range(600):
        c, t = call('/api/reviews/' + rid, None, 'GET')
        try:
            d = json.loads(t)
        except Exception:
            time.sleep(0.5)
            continue
        marks.setdefault(d.get('status'), round(time.time() - t0, 1))
        if d.get('status') in ('done', 'error'):
            say('%-24s %s через %6.1f с; %s; %s' % (label, d['status'], time.time() - t0,
                                                    marks, json.dumps(d, ensure_ascii=False)[:180]))
            return
        time.sleep(0.5)
    say(label, 'не дождались', marks)


run('база', '/staff/desk')
run('TEST-NET 192.0.2.1', 'http://192.0.2.1/')
run('RFC1918 10.255.255.1', 'http://10.255.255.1/')
run('база повторно', '/staff/desk')
say('DONE')
