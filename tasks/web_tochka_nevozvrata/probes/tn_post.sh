#!/bin/bash
B=http://89.108.127.99:14248
echo '== POST /api/session подробно =='
curl -s -m 15 -o /tmp/tn_b -w 'code=%{http_code} err=%{errormsg}\n' -X POST "$B/api/session" -H 'Content-Type: application/json' -d '{}'
head -c 200 /tmp/tn_b; echo
sleep 0.3
curl -s -m 15 -o /tmp/tn_b -w 'code=%{http_code} err=%{errormsg}\n' -X POST "$B/api/session"
head -c 200 /tmp/tn_b; echo
sleep 0.3
echo '== Allow-заголовки =='
curl -s -m 15 -D - -o /dev/null -X OPTIONS "$B/api/session" | head -12
sleep 0.3
curl -s -m 15 -D - -o /dev/null -X POST "$B/api/batches" | head -12
sleep 0.3
curl -s -m 15 -D - -o /dev/null -X PUT "$B/api/session" | head -12
sleep 0.3
echo '== состояние после осей =='
curl -s -m 15 "$B/api/batches"; echo
sleep 0.3
curl -s -m 15 "$B/api/session"; echo
sleep 0.3
curl -s -m 15 -o /tmp/tn_b -w 'export-ops code=%{http_code}\n' "$B/api/exports/EX-OPS-26-1042-c91e/download"
head -c 100 /tmp/tn_b; echo
echo DONE
