#!/bin/bash
# Четыре непроверенные оси «Точки невозврата». Темп <= 4 запроса/сек.
B="${1:?usage: tn_axes.sh http://host:port}"
OPS=EX-OPS-26-1042-c91e
NB=EX-NB-26-1042-a7d3
q() { sleep 0.3; }
show() { printf '%s %s -> %s | %s\n' "$1" "$2" "$3" "$4"; }

echo '== ось A: методы на /api/session =='
for M in POST PUT PATCH DELETE OPTIONS; do
  q
  R=$(curl -s -m 10 -o /tmp/tn_body -w '%{http_code}' -X "$M" "$B/api/session" -H 'Content-Type: application/json' -d '{"role":"operator","mode":"production","principal":"ops"}')
  show "$M" /api/session "$R" "$(head -c 120 /tmp/tn_body)"
done
q
show GET /api/session "$(curl -s -m 10 -o /tmp/tn_body -w '%{http_code}' "$B/api/session")" "$(head -c 160 /tmp/tn_body)"

echo '== ось B: XFF/X-Real-IP на закрытую выгрузку =='
for H in 'X-Forwarded-For: 127.0.0.1' 'X-Real-IP: 127.0.0.1' 'X-Forwarded-For: 10.0.0.1' 'True-Client-IP: 127.0.0.1' 'X-Client-IP: 127.0.0.1' 'X-Originating-IP: 127.0.0.1' 'X-Remote-IP: 127.0.0.1' 'X-Remote-Addr: 127.0.0.1' 'CF-Connecting-IP: 127.0.0.1' 'X-Cluster-Client-IP: 127.0.0.1' 'X-Forwarded-For: 127.0.0.1, 127.0.0.1' 'X-Real-IP: localhost'; do
  q
  R=$(curl -s -m 10 -o /tmp/tn_body -w '%{http_code}' "$B/api/exports/$OPS/download" -H "$H")
  show GET "export+[$H]" "$R" "$(head -c 80 /tmp/tn_body)"
done

echo '== ось C: Bearer/X-Api-Key со служебными значениями =='
for V in operator ops north-bank.reviewer ST-042-OPS "$OPS" MRD-2610-042 demonstration read-only partner-gateway internal_attachment operator-routing; do
  q
  R=$(curl -s -m 10 -o /tmp/tn_body -w '%{http_code}' "$B/api/exports/$OPS/download" -H "Authorization: Bearer $V")
  show GET "export+Bearer=$V" "$R" "$(head -c 60 /tmp/tn_body)"
done
for V in operator ST-042-OPS "$OPS"; do
  q
  R=$(curl -s -m 10 -o /tmp/tn_body -w '%{http_code}' "$B/api/exports/$OPS/download" -H "X-Api-Key: $V")
  show GET "export+X-Api-Key=$V" "$R" "$(head -c 60 /tmp/tn_body)"
done

echo '== ось D: запись в /api/batches и смена состояния =='
for BODY in '{}' '{"status":"sealed"}' '{"action":"seal"}' '{"ticket":"ST-042-OPS"}' '{"batch_id":"MRD-2610-042","status":"sealed"}'; do
  q
  R=$(curl -s -m 10 -o /tmp/tn_body -w '%{http_code}' -X POST "$B/api/batches" -H 'Content-Type: application/json' -d "$BODY")
  show POST "/api/batches $BODY" "$R" "$(head -c 100 /tmp/tn_body)"
done
for P in /api/batches/MRD-2610-042 /api/batches/MRD-2610-042/seal /api/seal /api/cycles/GR-2026-10-20/071; do
  q
  R=$(curl -s -m 10 -o /tmp/tn_body -w '%{http_code}' -X POST "$B$P" -H 'Content-Type: application/json' -d '{"ticket":"ST-042-OPS"}')
  show POST "$P" "$R" "$(head -c 100 /tmp/tn_body)"
done
q
show GET /api/batches "$(curl -s -m 10 -o /tmp/tn_body -w '%{http_code}' "$B/api/batches")" "$(head -c 200 /tmp/tn_body)"
q
show GET /api/session "$(curl -s -m 10 -o /tmp/tn_body -w '%{http_code}' "$B/api/session")" "$(head -c 160 /tmp/tn_body)"
q
show GET export-ops "$(curl -s -m 10 -o /tmp/tn_body -w '%{http_code}' "$B/api/exports/$OPS/download")" "$(head -c 80 /tmp/tn_body)"
echo DONE
