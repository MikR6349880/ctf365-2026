#!/bin/bash
# Проверка публичных Telegram-профилей по вариантам написания ника.
# t.me отдаёт страницу с блоком tgme_page_extra только если адрес существует.
set -u

for h in yuppii Yuppii yupp_i yuppii_ yupp11 yuppii_ctf; do
  printf '%-12s ' "$h"
  code=$(curl -s -o /tmp/tg.html -m 25 -L -A 'Mozilla/5.0' -w '%{http_code}' "https://t.me/$h" 2>/dev/null)
  if grep -q 'tgme_page_extra' /tmp/tg.html 2>/dev/null; then
    who=$(grep -oE '<div class="tgme_page_extra">[^<]+' /tmp/tg.html | sed 's/.*>//')
    name=$(grep -oE 'tgme_page_title[^>]*>[^<]+' /tmp/tg.html | sed 's/.*>//')
    echo "PROFILYAT: $who  [$name]"
  elif grep -qi 'if you have' /tmp/tg.html 2>/dev/null && grep -qi 'Telegram' /tmp/tg.html; then
    echo "нет такого адреса (HTTP $code)"
  else
    echo "не распознано (HTTP $code)"
  fi
  sleep 1
done
