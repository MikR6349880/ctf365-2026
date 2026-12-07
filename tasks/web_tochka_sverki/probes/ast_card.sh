#!/bin/bash
B=http://89.108.127.99:15248
I=INC-5045a88a7d42d60d
for P in "/incidents/$I" "/submit/$I" "/observations/$I" "/incident/$I" "/api/incidents/$I" "/api/submit/$I" "/$I" "/review/$I" "/admin/incidents/$I" "/admin/review/$I"; do
  sleep 0.25
  printf 'GET %s -> %s | %s\n' "$P" "$(curl -s -m 8 -o /tmp/ast/c -w '%{http_code}' "$B$P")" "$(head -c 80 /tmp/ast/c)"
done
echo DONE
