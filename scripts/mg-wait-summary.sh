#!/bin/bash
# Ожидание завершения maigret и сборка сводки "ник -> площадка -> URL".
# Запускать в госте отдельно: ssh kali 'setsid nohup bash /home/kali/mgwait.sh &'
set -u

MG=/home/kali/osint-team/mg
OUT=/home/kali/osint-team

while pgrep -f 'maigret yuppii' > /dev/null 2>&1; do
  sleep 20
done

sleep 3

if [ -d "$MG" ]; then
  ls -1 "$MG" > "$OUT/mg_listing.txt" 2>&1

  # по каждому нику: какие площадки и URL он дал
  : > "$OUT/mg_summary.txt"
  for f in "$MG"/*.txt "$MG"/*.json; do
    [ -e "$f" ] || continue
    {
      echo "=== $(basename "$f") ==="
      grep -oE 'https?://[^ "<>]+' "$f" | sort -u | head -40
    } >> "$OUT/mg_summary.txt"
  done
else
  echo "каталог $MG не создан" > "$OUT/mg_summary.txt"
fi

touch "$OUT/MG_READY"
