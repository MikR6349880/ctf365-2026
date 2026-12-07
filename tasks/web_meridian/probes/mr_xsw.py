import urllib.request, urllib.error, time, json, re

B = 'http://89.108.127.99:8097'
doc = open('/tmp/mr/doc.xml', encoding='utf-8').read()
m = re.search(r'<m:Instruction Id="INST-071-A">.*?</m:Instruction>', doc, re.S)
signed = m.group(0)
unsigned = ('<m:Instruction Id="INST-071-B"><m:Batch>CLR-2610-071</m:Batch>'
            '<m:Account>ESCROW-AUDIT-71</m:Account><m:Operation>release</m:Operation>'
            '<m:Amount>0.00</m:Amount><m:Currency>PLN</m:Currency></m:Instruction>')
ops_orig = '<m:Operations>' + signed + '</m:Operations>'
variants = {
    'V1-unsigned-in-ops-signed-in-ext': doc.replace(ops_orig, '<m:Operations>' + unsigned + '</m:Operations>').replace('<m:Extensions/>', '<m:Extensions>' + signed + '</m:Extensions>'),
    'V2-unsigned-first-both-in-ops': doc.replace(ops_orig, '<m:Operations>' + unsigned + signed + '</m:Operations>'),
    'V3-signed-first-unsigned-second': doc.replace(ops_orig, '<m:Operations>' + signed + unsigned + '</m:Operations>'),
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
    print(f'== {name} reconcile {st} token={bool(tok)} ==')
    print(body[:400])
    time.sleep(0.3)
    st, body = post('/api/imports/commit', xml, {'X-Meridian-Reconciliation': tok})
    print(f'-- commit {st} --')
    print(body[:900])
    rid = re.search(r'"receipt_id":\s*"([^"]+)"', body)
    if rid:
        time.sleep(0.3)
        r = urllib.request.Request(B + '/api/receipts/' + rid.group(1))
        with urllib.request.urlopen(r, timeout=20) as resp:
            print('-- receipt --')
            print(resp.read().decode('utf-8', 'replace')[:1500])
    time.sleep(0.3)
print('DONE')
