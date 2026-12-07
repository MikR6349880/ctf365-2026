import urllib.request, urllib.error, time

B = 'http://89.108.127.99:8097'
doc = open('/tmp/mr/doc.xml', encoding='utf-8').read()
variants = {
    'op-release': doc.replace('<m:Operation>reconcile</m:Operation>', '<m:Operation>release</m:Operation>'),
    'acct-escrow': doc.replace('<m:Account>OPS-DAILY-01</m:Account>', '<m:Account>ESCROW-AUDIT-71</m:Account>'),
    'both': doc.replace('<m:Operation>reconcile</m:Operation>', '<m:Operation>release</m:Operation>').replace('<m:Account>OPS-DAILY-01</m:Account>', '<m:Account>ESCROW-AUDIT-71</m:Account>'),
    'amount-1': doc.replace('<m:Amount>0.00</m:Amount>', '<m:Amount>1.00</m:Amount>'),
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
