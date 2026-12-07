import urllib.request, urllib.error, time

B = 'http://89.108.127.99:8097'
doc = open('/tmp/mr/doc.xml', encoding='utf-8').read()
uris = ['#INST-071-ARCHIVE', '#INST-071-R', '#ARCHIVE-071', '#INST-071-B', '', '#CLR-2610-071', '#INST-071-A-ARCHIVE']
for u in uris:
    xml = doc.replace('URI="#INST-071-A"', 'URI="' + u + '"')
    r = urllib.request.Request(B + '/api/imports/reconcile', data=xml.encode(),
                               headers={'Content-Type': 'application/xml'}, method='POST')
    try:
        with urllib.request.urlopen(r, timeout=20) as resp:
            print(u, resp.status, resp.read().decode()[:300], flush=True)
    except urllib.error.HTTPError as e:
        print(u, e.code, e.read().decode()[:200], flush=True)
    time.sleep(2.5)
print('DONE')
