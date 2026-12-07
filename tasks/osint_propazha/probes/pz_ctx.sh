#!/bin/bash
set -u
B=https://codeby.net
N=tstststststs.310454
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
W=/home/kali/cases/osint_propazha; mkdir -p $W
curl -sSL -m 30 -A "$UA" -o $W/profile.html "$B/members/$N/"
curl -sSL -m 30 -A "$UA" -o $W/about.html "$B/members/$N/about/"
echo "profile $(wc -c < $W/profile.html), about $(wc -c < $W/about.html)"
echo "════ контекст UUID ════"
python3 - <<'PY'
import re, html
for fn in ('/home/kali/cases/osint_propazha/profile.html','/home/kali/cases/osint_propazha/about.html'):
    d = open(fn, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'6ad607e3-1e30-83eb-8f3e-12611f43866d', d):
        s = d[max(0,m.start()-700):m.start()+400]
        s = re.sub(r'<script.*?</script>','',s,flags=re.S)
        t = re.sub(r'\s+',' ', html.unescape(re.sub(r'<[^>]+>',' | ',s)))
        print(f'── {fn.split("/")[-1]}:')
        print('  ', t[:600])
        print()
PY
echo "════ все внешние ссылки профиля ════"
grep -aoE 'href="https?://[^"]+"' $W/profile.html $W/about.html | sed 's/.*href="//;s/"//' | grep -v codeby.net | sort -u | head -20
