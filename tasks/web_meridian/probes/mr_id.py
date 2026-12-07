import urllib.request, urllib.error, time, json, re

B = 'http://89.108.127.99:8097'
doc = open('/tmp/mr/doc.xml', encoding='utf-8').read()
old = '<!DOCTYPE m:ClearingEnvelope SYSTEM "file:///app/private/clearing.dtd">'
variants = {
    'id-attlist-system': doc.replace(old, old[:-1] + ' [<!ATTLIST m:Instruction Id ID #IMPLIED>]>'),
    'id-attlist-nosystem': doc.replace(old, '<!DOCTYPE m:ClearingEnvelope [<!ATTLIST m:Instruction Id ID #IMPLIED><!ENTITY footer "Meridian Clearing Network | Reconciliation record | Internal use">]>'),
    'id-attlist-any': doc.replace(old, old[:-1] + ' [<!ATTLIST * Id ID #IMPLIED>]>'),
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
    print(body[:500], flush=True)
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
