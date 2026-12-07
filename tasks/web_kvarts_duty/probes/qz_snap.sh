#!/bin/bash
B=http://89.108.127.99:8099
for Q in 'next=1' 'queue=1' 'index=1' 'offset=1' 'page=2' 'seq=1' 'after=RCP-2610-047' 'cursor=1' 'version=2' 'rev=2' 'pending=1' 'state=queued' 'status=queued' 'head=1' 'tail=1'; do
  sleep 0.25
  printf '%s -> %s | %s\n' "$Q" "$(curl -s -m 8 -o /tmp/qz_b -w '%{http_code}' "$B/api/snapshots/RCP-2610-047?$Q")" "$(head -c 110 /tmp/qz_b)"
done
for P in /api/snapshots/RCP-2610-047/next /api/snapshots/RCP-2610-047/queue /api/snapshots/next /api/snapshots/current /api/snapshots/latest /api/snapshots/pending; do
  sleep 0.25
  printf 'GET %s -> %s | %s\n' "$P" "$(curl -s -m 8 -o /tmp/qz_b -w '%{http_code}' "$B$P")" "$(head -c 110 /tmp/qz_b)"
done
echo DONE
