#!/bin/bash
U=6ad607e3-1e30-83eb-8f3e-12611f43866d
P='https://codeby.net/members/tstststststs.310454/'
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

fetch_wb() {
  curl -sS -m 40 -o /tmp/wb.bin -w '%{http_code} %{size_download} %{url_effective}\n' -L --max-redirs 4 "$1"
  if [ "$(head -c2 /tmp/wb.bin | od -An -tx1 | tr -d ' \n')" = "1f8b" ]; then
    mv /tmp/wb.bin /tmp/wb.bin.gz; gunzip -f /tmp/wb.bin.gz
  fi
  grep -aoE 'CTF365\{[^}]{0,120}\}' /tmp/wb.bin | sort -u | head -5
  grep -aoE '<title>[^<]{0,120}' /tmp/wb.bin | head -2
}

echo '== CDX prefix profile (retry) =='
curl -sS -m 30 "http://web.archive.org/cdx/search/cdx?url=codeby.net/members/tstststststs.310454/&matchType=prefix&fl=timestamp,original,statuscode&collapse=urlkey" | head -30
sleep 0.4
for T in 20261019 20261101 20261201 20261204; do
  echo "== available profile @ $T =="
  curl -sS -m 25 "https://archive.org/wayback/available?url=codeby.net/members/tstststststs.310454/&timestamp=$T" | head -c 400; echo
  sleep 0.4
done
echo '== wayback direct: chatgpt share =='
fetch_wb "https://web.archive.org/web/2026id_/https://chatgpt.com/share/$U"
sleep 0.4
echo '== wayback direct: chat.openai share =='
fetch_wb "https://web.archive.org/web/2026id_/https://chat.openai.com/share/$U"
sleep 0.4
echo '== available: chat.openai share =='
curl -sS -m 25 "https://archive.org/wayback/available?url=chat.openai.com/share/$U" | head -c 400; echo
sleep 0.4
echo '== archive.today: profile =='
curl -sS -m 30 -A "$UA" -o /tmp/at.html -w '%{http_code} %{size_download} %{url_effective}\n' -L "https://archive.ph/newest/$P"
grep -aoE 'CTF365\{[^}]{0,120}\}' /tmp/at.html | sort -u | head -5
sleep 0.4
echo '== archive.today: share =='
curl -sS -m 30 -A "$UA" -o /tmp/at2.html -w '%{http_code} %{size_download} %{url_effective}\n' -L "https://archive.ph/newest/https://chatgpt.com/share/$U"
grep -aoE 'CTF365\{[^}]{0,120}\}' /tmp/at2.html | sort -u | head -5
sleep 0.4
echo '== available: platform task uuid =='
curl -sS -m 25 "https://archive.org/wayback/available?url=365.hackerlab.pro/tasks/$U" | head -c 400; echo
sleep 0.4
echo '== wayback direct: platform task uuid =='
fetch_wb "https://web.archive.org/web/2026id_/https://365.hackerlab.pro/tasks/$U"
sleep 0.4
echo '== CDX: hackerlab tasks uuid =='
curl -sS -m 30 "http://web.archive.org/cdx/search/cdx?url=365.hackerlab.pro/tasks/$U&matchType=prefix&fl=timestamp,original,statuscode" | head -10
echo DONE
