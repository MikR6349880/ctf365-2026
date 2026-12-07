#!/bin/sh
# Загрузка страницы с браузерными заголовками: часть учебных ресурсов (WordPress +
# Mod_Security) отдаёт «Not Acceptable!» на запросы без нормального User-Agent и Accept.
# Использование: fetch-page.sh <URL> <файл-результат>
set -e

url="$1"
out="$2"

curl -sSL -m 120 \
  -H 'User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:153.0) Gecko/20100101 Firefox/153.0' \
  -H 'Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8' \
  -H 'Accept-Language: en-US,en;q=0.5' \
  -o "$out" "$url"

echo "size: $(wc -c < "$out")"
