import urllib.request, urllib.error, time, json, re

B = 'http://89.108.127.99:8097'
doc = open('/tmp/mr/doc.xml', encoding='utf-8').read()
unsigned_env = ('<?xml version="1.0" encoding="UTF-8"?>'
                '<m:ClearingEnvelope xmlns:m="urn:meridian:clearing:2024" Version="3.1">'
                '<m:Header><m:Package>CLR-2610-071</m:Package><m:Origin>MBR-PL-084</m:Origin>'
                '<m:Destination>NET-SETTLEMENT</m:Destination><m:CreatedAt>2026-10-14T09:42:17Z</m:CreatedAt></m:Header>'
                '<m:Operations><m:Instruction Id="INST-071-B"><m:Batch>CLR-2610-071</m:Batch>'
                '<m:Account>ESCROW-AUDIT-71</m:Account><m:Operation>release</m:Operation>'
                '<m:Amount>0.00</m:Amount><m:Currency>PLN</m:Currency></m:Instruction></m:Operations>'
                '<m:Extensions/><m:Narrative>&footer;</m:Narrative></m:ClearingEnvelope>')
rel_op = doc.replace('<m:Operation>reconcile</m:Operation>', '<m:Operation>release</m:Operation>')
rel_acct = doc.replace('<m:Account>OPS-DAILY-01</m:Account>', '<m:Account>ESCROW-AUDIT-71</m:Account>')
rel_both = rel_op.replace('<m:Account>OPS-DAILY-01</m:Account>', '<m:Account>ESCROW-AUDIT-71</m:Account>')
variants = {'unsigned-release': unsigned_env, 'signed-op-release': rel_op,
            'signed-acct-escrow': rel_acct, 'signed-both': rel_both}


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
    st, body = post('/api/imports/reconcile', doc)
    tok = ''
    try:
        tok = json.loads(body).get('reconciliation_token', '')
    except Exception:
        pass
    time.sleep(0.3)
    st, body = post('/api/imports/commit', xml, {'X-Meridian-Reconciliation': tok})
    print(f'== {name} commit {st} ==')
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
