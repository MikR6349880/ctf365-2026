#!/bin/bash
B=http://89.108.127.99:8097
for P in /static/app.py /app.py /api/documents/app.py /static/../app.py /api/documents/compatibility/app.py /source /app /api/source; do
  sleep 2.5
  printf 'GET %s -> %s %s\n' "$P" "$(curl -s -m 10 -o /tmp/mr/s -w '%{http_code}' "$B$P")" "$(head -c 70 /tmp/mr/s)"
done
echo DONE
