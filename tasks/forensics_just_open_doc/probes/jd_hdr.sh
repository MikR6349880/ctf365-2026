#!/bin/bash
set -u
C=http://89.108.116.126:8104
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0'
KEY=584453851f29430a4b3310a1287c59549e37d4ceb305a50b685515d2ef62bc10
CH=$(curl -sS -m 15 -A "$UA" -X POST "$C/api/register" -H 'Content-Type: application/json' -d '{"bot_id":"tb01"}' | python3 -c 'import sys,json;print(json.load(sys.stdin)["challenge"])')
RESP=$(python3 -c "import hmac,hashlib,sys;print(hmac.new(bytes.fromhex('$KEY'),bytes.fromhex('$CH'),hashlib.sha256).hexdigest())")
TOK=$(curl -sS -m 15 -A "$UA" -X POST "$C/api/auth" -H 'Content-Type: application/json' -d "{\"bot_id\":\"tb01\",\"challenge\":\"$CH\",\"response\":\"$RESP\"}" | python3 -c 'import sys,json;print(json.load(sys.stdin)["session_token"])')
echo "════ заголовки /api/commands ════"
curl -sS -m 20 -A "$UA" -D - -o /tmp/cmds.bin "$C/api/commands" -H "Authorization: Bearer $TOK" | head -15
echo "размер: $(wc -c < /tmp/cmds.bin)"
echo "первые 64 байта hex:"; head -c 64 /tmp/cmds.bin | xxd | head -4
echo "последние 32 байта hex:"; tail -c 32 /tmp/cmds.bin | xxd
echo "════ есть ли печатный hex-подобный текст ════"
head -c 200 /tmp/cmds.bin | tr -c '0-9a-fA-F' '.' | head -c 200; echo
