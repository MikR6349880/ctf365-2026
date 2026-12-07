#!/bin/bash
B=http://89.108.127.99:15248
bash /tmp/ast_op.sh > /tmp/ast/op.log 2>&1
tail -20 /tmp/ast/op.log
echo '== /admin/login =='
curl -s -m 10 -o /tmp/ast/login.html -w '%{http_code} %{size_download}\n' "$B/admin/login"
grep -aoE '(name|action|placeholder)="[^"]{1,80}"' /tmp/ast/login.html | sort -u | head -12
grep -aoiE '.{0,40}(оператор|пароль|отдых|перерыв|смен|password).{0,120}' /tmp/ast/login.html | head -10
echo DONE
