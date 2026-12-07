#!/bin/bash
U=6ad607e3-1e30-83eb-8f3e-12611f43866d
for f in /tmp/at.html /tmp/at2.html; do
  echo "== $f =="
  grep -aoE '<title>[^<]{0,150}' "$f" | head -3
  grep -aoiE '(not archived|no snapshots|not been archived|captcha|cloudflare|checking your browser|just a moment)[^<]{0,80}' "$f" | head -5
  echo "-- упоминания ника/UUID:"
  grep -aoc 'tstststststs' "$f"; grep -aoc "$U" "$f"
  echo "-- первые ссылки:"
  grep -aoE 'href="[^"]{0,100}' "$f" | head -8
  sleep 0.3
done
echo '== пауза 90 с против 429 =='
sleep 90
echo '== CDX: chatgpt share (одиночный запрос) =='
curl -sS -m 60 "http://web.archive.org/cdx/search/cdx?url=chatgpt.com/share/$U&matchType=prefix&fl=timestamp,original,statuscode" | head -10
sleep 20
echo '== wayback direct: chatgpt share (повтор) =='
curl -sS -m 60 -o /tmp/wb.bin -w '%{http_code} %{size_download} %{url_effective}\n' -L --max-redirs 4 "https://web.archive.org/web/2026id_/https://chatgpt.com/share/$U"
if [ "$(head -c2 /tmp/wb.bin | od -An -tx1 | tr -d ' \n')" = "1f8b" ]; then
  mv /tmp/wb.bin /tmp/wb.bin.gz; gunzip -f /tmp/wb.bin.gz
fi
grep -aoE 'CTF365\{[^}]{0,120}\}' /tmp/wb.bin | sort -u | head -5
grep -aoE '<title>[^<]{0,150}' /tmp/wb.bin | head -2
sleep 20
echo '== CDX: platform task uuid (повтор) =='
curl -sS -m 60 "http://web.archive.org/cdx/search/cdx?url=365.hackerlab.pro/tasks/$U&matchType=prefix&fl=timestamp,original,statuscode" | head -10
sleep 20
echo '== wayback direct: platform task uuid (повтор) =='
curl -sS -m 60 -o /tmp/wb2.bin -w '%{http_code} %{size_download} %{url_effective}\n' -L --max-redirs 4 "https://web.archive.org/web/2026id_/https://365.hackerlab.pro/tasks/$U"
if [ "$(head -c2 /tmp/wb2.bin | od -An -tx1 | tr -d ' \n')" = "1f8b" ]; then
  mv /tmp/wb2.bin /tmp/wb2.bin.gz; gunzip -f /tmp/wb2.bin.gz
fi
grep -aoE 'CTF365\{[^}]{0,120}\}' /tmp/wb2.bin | sort -u | head -5
grep -aoE '<title>[^<]{0,150}' /tmp/wb2.bin | head -2
echo DONE
