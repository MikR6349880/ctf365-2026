import urllib.request, urllib.error, time, json, re

B = 'http://89.108.127.99:8097'
doc = open('/tmp/mr/doc.xml', encoding='utf-8').read()
variants = {
    'ver24': doc.replace('Version="3.1"', 'Version="2.4"'),
    'dest-archive': doc.replace('<m:Destination>NET-SETTLEMENT</m:Destination>', '<m:Destination>ARCHIVE</m:Destination>'),
    'dest-net-archive': doc.replace('<m:Destination>NET-SETTLEMENT</m:Destination>', '<m:Destination>NET-ARCHIVE</m:Destination>'),
    'ver24-dest-archive': doc.replace('Version="3.1"', 'Version="2.4"').replace('<m:Destination>NET-SETTLEMENT</m:Destination>', '<m:Destination>ARCHIVE</m:Destination>'),
}


def post(path, xml, headers=None):
    h = {'Content-Type': 'application/xml'}
    h.update(headers or {})
    r = urllib.request.Request(B + path, data=xml.encode(), headers=h, method='POST')
    try:
        with urllib.request.urlopen(r, timeout=20) as resp:
            return resp.status, resp.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')


for name, xml in variants.items():
    st, body = post('/api/imports/reconcile', xml)
    tok = ''
    try:
        tok = json.loads(body).get('reconciliation_token', '')
    except Exception:
        pass
    print(f'== {name} reconcile {st} tok={bool(tok)} ==', flush=True)
    if st != 200:
        print(body[:300], flush=True)
    time.sleep(2.5)
    st, body = post('/api/imports/commit', xml, {'X-Meridian-Reconciliation': tok})
    print(f'-- commit {st} --', flush=True)
    print(body[:900], flush=True)
    rid = re.search(r'"receipt_id":\s*"([^"]+)"', body)
    if rid:
        time.sleep(2.5)
        r = urllib.request.Request(B + '/api/receipts/' + rid.group(1))
        with urllib.request.urlopen(r, timeout=20) as resp:
            print('-- receipt --', flush=True)
            print(resp.read().decode('utf-8', 'replace')[:1500], flush=True)
    time.sleep(2.5)
print('DONE')
