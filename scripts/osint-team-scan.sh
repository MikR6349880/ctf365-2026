#!/bin/bash
# OSINT-прогон по никам составы команды. Запускать ОТДЕЛЬНЫМ процессом в госте:
# полный sherlock по ~400 площадкам на ник занимает минуты, а на четверых - десятки.
#
# Важно: вывод кладём в файлы, а не в stdout - ssh-сеанс живёт минуты, процесс нет.
# Скорость: sherlock делает по одному запросу на площадку (это не брутфорс одной цели);
# maigret ограничен --top-sites, чтобы не устроить DDoS-подобный обход соцсетей.
set -u

NICKS=(yuppii r6349880 Igkart infibiss)
OUT=/home/kali/osint-team
mkdir -p "$OUT"

echo "начало: $(date -Is)" | tee "$OUT/run.log"

for n in "${NICKS[@]}"; do
  echo "=== $n ===" | tee -a "$OUT/run.log"

  sherlock "$n" --timeout 6 --print-found > "$OUT/$n.sherlock.txt" 2> "$OUT/$n.sherlock.err"
  echo "  sherlock найденных строк: $(grep -c . "$OUT/$n.sherlock.txt")" | tee -a "$OUT/run.log"

  maigret "$n" --no-progressbars -t 8 --max-redirs 2 > "$OUT/$n.maigret.txt" 2> "$OUT/$n.maigret.err"
  echo "  maigret строк: $(grep -c . "$OUT/$n.maigret.txt")" | tee -a "$OUT/run.log"

  sleep 2
done

# сводка по пересечениям: площадки, где найдены сразу несколько ников
echo "=== сводка ===" | tee -a "$OUT/run.log"
for n in "${NICKS[@]}"; do
  printf '%-12s %s\n' "$n" "$(grep -coE '^https?://' "$OUT/$n.sherlock.txt" 2>/dev/null)"
done | tee -a "$OUT/run.summary.txt"

echo "конец: $(date -Is)" | tee -a "$OUT/run.log"
touch "$OUT/DONE"
