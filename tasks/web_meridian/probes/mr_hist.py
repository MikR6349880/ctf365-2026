import urllib.request, urllib.error, time, re

B = 'http://89.108.127.99:8097'
doc = open('/tmp/mr/doc.xml', encoding='utf-8').read()
sig = re.search(r'<ds:Signature>.*?</ds:Signature>', doc, re.S).group(0)
variants = {
    'ext-authref': doc.replace('<m:Extensions/>', '<m:Extensions><m:AuthorizationRef>INST-071-A</m:AuthorizationRef></m:Extensions>'),
    'ext-archref': doc.replace('<m:Extensions/>', '<m:Extensions><m:ArchiveRef>CLR-2610-071</m:ArchiveRef></m:Extensions>'),
    'ext-historic': doc.replace('<m:Extensions/>', '<m:Extensions><m:HistoricAuthorization>INST-071-A</m:HistoricAuthorization></m:Extensions>'),
    'ext-replay': doc.replace('<m:Extensions/>', '<m:Extensions><m:Replay Source="CLR-2610-071"/></m:Extensions>'),
    'second-signature': doc.replace('</m:Header>', sig + '</m:Header>'),
}
for name, xml in variants.items():
    r = urllib.request.Request(B + '/api/imports/reconcile', data=xml.encode(),
                               headers={'Content-Type': 'application/xml'}, method='POST')
    try:
        with urllib.request.urlopen(r, timeout=20) as resp:
            print(name, resp.status, resp.read().decode()[:400], flush=True)
    except urllib.error.HTTPError as e:
        print(name, e.code, e.read().decode()[:250], flush=True)
    time.sleep(2.5)
print('DONE')
