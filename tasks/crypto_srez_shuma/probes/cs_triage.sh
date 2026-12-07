#!/bin/bash
set -u
D=~/cases/crypto_srez_shuma
mkdir -p "$D/extract"
cd "$D" || exit 1
echo '== download =='
curl -sS -m 180 -o crypto_hard.zip -w '%{http_code} %{size_download}\n' 'https://365.hackerlab.pro/game_api/files/download?folder=files_9956b665-8bf3-42b3-9160-fc2618034f29&name=crypto_hard&type=zip'
file crypto_hard.zip
sha256sum crypto_hard.zip
echo '== unzip =='
cd extract || exit 1
unzip -o ../crypto_hard.zip > /tmp/cs_unzip.log 2>&1
tail -5 /tmp/cs_unzip.log
echo '== состав =='
find . -type f -printf '%s\t%p\n' | sort -rn | head -40
echo '== flag-sweep по извлечённому =='
grep -rEao 'CTF365\{[^}]{1,200}\}' . | head -10
echo '== flag-sweep по архиву (ascii/utf16) =='
strings -a -n 6 ../crypto_hard.zip | grep -Eo 'CTF365\{[^}]{1,200}\}' | head -5
strings -el ../crypto_hard.zip | grep -Eo 'CTF365\{[^}]{1,200}\}' | head -5
echo '== текстовые файлы: головы =='
for f in $(find . -type f \( -name '*.md' -o -name '*.txt' -o -name '*.json' -o -name '*.csv' -o -name '*.py' -o -name '*.log' \) | head -12); do
  echo "--- $f"; head -c 600 "$f"; echo
done
echo DONE
