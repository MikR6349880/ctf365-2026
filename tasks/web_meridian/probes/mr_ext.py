import urllib.request, urllib.error, time, json, re

B = 'http://89.108.127.99:8097'
doc = open('/tmp/mr/doc.xml', encoding='utf-8').read()
m = re.search(r'<m:Instruction Id="INST-071-A">.*?</m:Instruction>', doc, re.S)
signed = m.group(0)
unsigned = ('<m:Instruction Id="INST-071-B"><m:Batch>CLR-2610-071</m:Batch>'
            '<m:Account>ESCROW-AUDIT-71</m:Account><m:Operation>release</m:Operation>'
            '<m:Amount>0.00</m:Amount><m:Currency>PLN</m:Currency></m:Instruction>')
unsigned_sameid = unsigned.replace('Id="INST-071-B"', 'Id="INST-071-A"')
variants = {
    'W1-signed-ops-unsigned-ext': doc.replace('<m:Extensions/>', '<m:Extensions>' + unsigned + '</m:Extensions>'),
    'W2-signed-ops-unsigned-ext-sameid': doc.replace('<m:Extensions/>', '<m:Extensions>' + unsigned_sameid + '</m:Extensions>'),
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
    print(f'== {name} reconcile {st} ==', flush=True)
    print(body[:400], flush=True)
    tok = ''
    try:
        tok = json.loads(body).get('reconciliation_token', '')
    except Exception:
        pass
    if tok:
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
