#!/bin/bash
B=http://89.108.127.99:15248
curl -s -m 10 -o /tmp/ast/submit.html -w 'GET /submit -> %{http_code} %{size_download}\n' "$B/submit"
sleep 0.3
curl -s -m 10 -o /tmp/ast/app.js -w 'GET /static/js/app.js -> %{http_code} %{size_download}\n' "$B/static/js/app.js"
sleep 0.3
echo '== app.js пути =='
grep -aoE "'/[a-zA-Z0-9_/.-]+'|\"/[a-zA-Z0-9_/.-]+\"|`/[a-zA-Z0-9_/.${}-]+`" /tmp/ast/app.js | sort -u | head -30
echo '== submit.html формы/поля =='
grep -aoE '(action|name|id|href|src)="[^"]{1,100}"' /tmp/ast/submit.html | sort -u | head -40
echo '== root.html текст про status/rest/review =='
grep -aoE '.{60}(Rest|REVIEW|review|status).{160}' /tmp/ast/root.html | head -12
echo DONE
