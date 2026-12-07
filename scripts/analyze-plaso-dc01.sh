#!/bin/bash
# Дождаться окончания plaso-log2timeline, затем выгрузить таймлайн и сделать выборки.
# Запускать в фоне: результат кладётся в /home/kali/dfir/analysis/
set -u

STORAGE=/home/kali/dfir/dc01.plaso
OUT=/home/kali/dfir/analysis
mkdir -p "$OUT"

echo "[1/4] ожидание plaso..."
while pgrep -f 'plaso-log2timeline' >/dev/null 2>&1; do sleep 30; done
sleep 5
echo "plaso завершился; размер хранилища:" | tee "$OUT/00_summary.txt"
ls -lh "$STORAGE" | tee -a "$OUT/00_summary.txt"

echo "[2/4] сводка хранилища (pinfo)..."
plaso-pinfo -u "$STORAGE" > "$OUT/pinfo.txt" 2>&1
grep -A25 -iE 'date and time range|event tags and counts' "$OUT/pinfo.txt" | head -40

echo "[3/4] полный CSV таймлайна..."
plaso-psort -q -o l2tcsv -w "$OUT/full.csv" "$STORAGE" 2>"$OUT/psort.err"
echo "строк в full.csv: $(wc -l < "$OUT/full.csv")"

echo "[4/4] выборки..."
# окно атаки: 18.09.2020 21:30 - 19.09.2020 01:30 UTC
awk -F',' 'NR==1 || ($1 >= "2020-09-18T21:30" && $1 <= "2020-09-19T01:30")' "$OUT/full.csv" > "$OUT/window_attack.csv" 2>/dev/null
echo "событий в окне атаки: $(( $(wc -l < "$OUT/window_attack.csv") - 1 ))"

for pat in coreupdater svcHost svch0st ingreslock attacker PortalGun UsnJrnl \$MFT prefetch; do
  n=$(grep -icE "$pat" "$OUT/full.csv" 2>/dev/null || echo 0)
  printf '%-14s %s\n' "$pat" "$n"
done

grep -iE 'coreupdater|svcHost|svch0st|attacker|PortalGun' "$OUT/full.csv" > "$OUT/suspicious.csv" 2>/dev/null
echo "подозрительных строк: $(wc -l < "$OUT/suspicious.csv")"

echo "готово: $(date -Is)"
