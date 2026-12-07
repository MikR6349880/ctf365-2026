#!/bin/bash
B=http://89.108.127.99:8097
mkdir -p /tmp/mr
curl -s -m 10 -D /tmp/mr/h_root -o /tmp/mr/root.html -w 'GET / -> %{http_code} %{size_download}\n' "$B/"
sleep 0.3
curl -s -m 10 -o /tmp/mr/robots -w 'GET /robots.txt -> %{http_code} %{size_download}\n' "$B/robots.txt"
sleep 0.3
echo '== заголовки =='
head -10 /tmp/mr/h_root
echo '== пути/формы =='
grep -aoE '(action|href|src)="[^"]{1,120}"' /tmp/mr/root.html | sort -u | head -30
echo '== слова =='
grep -aoiE 'sign|signature|verify|execute|settlement|archive|document|batch|ops|internal|flag' /tmp/mr/root.html | sort | uniq -c | head -20
echo '== js =='
grep -aoE 'src="[^"]+\.js[^"]*"' /tmp/mr/root.html | sort -u
echo DONE
