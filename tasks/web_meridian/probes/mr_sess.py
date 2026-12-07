import urllib.request, urllib.error, http.cookiejar, time, json, re

B = 'http://89.108.127.99:8097'
doc = open('/tmp/mr/doc.xml', encoding='utf-8').read()
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))


def post(path, xml, headers=None):
    h = {'Content-Type': 'application/xml'}
    h.update(headers or {})
    r = urllib.request.Request(B + path, data=xml.encode(), headers=h, method='POST')
    try:
        with op.open(r, timeout=20) as resp:
            return resp.status, resp.read().decode('utf-8', 'replace'), dict(resp.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace'), dict(e.headers)


st, body, hd = post('/api/imports/preview', doc)
print('preview', st, 'cookies:', [c.name for c in cj], flush=True)
print(body[:300], flush=True)
time.sleep(2.5)
st, body, hd = post('/api/imports/reconcile', doc)
print('reconcile', st, flush=True)
print(body[:500], flush=True)
tok = ''
try:
    tok = json.loads(body).get('reconciliation_token', '')
except Exception:
    pass
if tok:
    time.sleep(2.5)
    st, body, hd = post('/api/imports/commit', doc, {'X-Meridian-Reconciliation': tok})
    print('commit', st, flush=True)
    print(body[:900], flush=True)
    rid = re.search(r'"receipt_id":\s*"([^"]+)"', body)
    if rid:
        time.sleep(2.5)
        with op.open(B + '/api/receipts/' + rid.group(1), timeout=20) as resp:
            print('receipt:', resp.read().decode('utf-8', 'replace')[:1500], flush=True)
print('DONE')
