#!/bin/bash
B=http://89.108.127.99:15248
mkdir -p /tmp/ast
curl -s -m 10 -D /tmp/ast/h_root -o /tmp/ast/root.html -w 'GET / -> %{http_code} %{size_download}\n' "$B/"
sleep 0.3
curl -s -m 10 -o /tmp/ast/robots -w 'GET /robots.txt -> %{http_code} %{size_download}\n' "$B/robots.txt"
sleep 0.3
echo '== заголовки / =='
head -12 /tmp/ast/h_root
echo '== пути и формы в root.html =='
grep -aoE '(action|href|src)="[^"]{1,120}"' /tmp/ast/root.html | sort -u | head -30
echo '== слова =='
grep -aoiE 'observation|incident|attach|upload|operator|review|audit|flag|queue|break|rest|shift' /tmp/ast/root.html | sort | uniq -c | head -20
echo '== js-файлы =='
grep -aoE 'src="[^"]+\.js[^"]*"' /tmp/ast/root.html | sort -u
echo DONE
