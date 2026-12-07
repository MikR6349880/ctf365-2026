#!/bin/bash
B=http://89.108.127.99:8099
for P in /api/queue /queue /api/queues /api/dispatch /api/dispatch/queue /api/terminal /api/terminal/queue /api/jobs /jobs /api/reviews/queue /api/snapshots /api/snapshots/queue /api/receipts /api/receipts/queue /api/inbox /inbox /api/outbox /outbox /api/signoff /signoff /api/desk /desk /staff/queue /staff/dispatch /api/reviews; do
  sleep 0.25
  printf 'GET %s -> %s | %s\n' "$P" "$(curl -s -m 8 -o /tmp/qz_b -w '%{http_code}' "$B$P")" "$(head -c 150 /tmp/qz_b)"
done
echo DONE
