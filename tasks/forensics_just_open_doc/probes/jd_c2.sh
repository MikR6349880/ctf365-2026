#!/bin/bash
set -u
C=http://89.108.116.126:8104
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'
echo "══════════ solve_deaddrop.py ══════════"
python3 /tmp/solve_deaddrop.py 2>&1 | head -10
echo
echo "══════════ C2: базовая разведка (≤4 запроса/сек) ══════════"
for p in / /api /api/register /api/auth /api/command /api/data /api/result /health /status; do
  printf 'GET %-16s -> ' "$p"
  curl -sS -m 15 -A "$UA" -o /tmp/c2 -w '%{http_code} %{size_download} %{content_type}' "$C$p"
  echo "   $(head -c 200 /tmp/c2 | tr -d '\n')"
  sleep 0.4
done
echo
echo "══════════ POST /api/register (как в DLL) ══════════"
curl -sS -m 15 -A "$UA" -i -X POST "$C/api/register" -H 'Content-Type: application/json' \
  -H 'Accept: application/json,*/*' -d '{"bot_id":"tb01"}' | head -20
sleep 0.4
echo
echo "══════════ POST /api/register пустой ══════════"
curl -sS -m 15 -A "$UA" -X POST "$C/api/register" -H 'Content-Type: application/json' -d '{}' | head -c 400
echo
