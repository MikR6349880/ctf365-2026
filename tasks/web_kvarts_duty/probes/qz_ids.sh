#!/bin/bash
B=http://89.108.127.99:8099
for i in 048 049 050 051 052 053 054 055 056 057 058 059 060; do
  sleep 0.25
  printf 'RCP-2610-%s -> %s | %s\n' "$i" "$(curl -s -m 6 -o /tmp/qz_b -w '%{http_code}' "$B/api/snapshots/RCP-2610-$i")" "$(head -c 60 /tmp/qz_b)"
done
for i in 001 002 003 047 048; do
  sleep 0.25
  printf 'RCP-2611-%s -> %s\n' "$i" "$(curl -s -m 6 -o /tmp/qz_b -w '%{http_code}' "$B/api/snapshots/RCP-2611-$i")"
done
echo DONE
