#!/bin/bash
# Разбор извлечённого bulk_extractor USN-журнала средствами plaso.
# Смысл: полный прогон plaso по образу 4,6 ГБ идёт долго, а USN-журнал уже
# вырезан BE в отдельные потоки $J (сотни КБ) - plaso читает их напрямую и
# даёт события переименования/создания/подтасовки времени за минуты.
set -u

SRC=/home/kali/dfir/be/ntfsusn_carved/000
WORK=/home/kali/dfir/usn
mkdir -p "$WORK"

cp "$SRC"/*.UsnJrnl-J "$WORK/" 2>/dev/null
echo "файлов \$J: $(ls "$WORK" | wc -l)"

plaso-log2timeline -q --storage-file "$WORK/usn.plaso" "$WORK" > "$WORK/l2t.log" 2>&1
echo "log2timeline rc=$?; хранилище:"
ls -lh "$WORK/usn.plaso" 2>/dev/null

plaso-psort -q -o l2tcsv -w "$WORK/usn.csv" "$WORK/usn.plaso" > "$WORK/psort.log" 2>&1
echo "строк в usn.csv: $(wc -l < "$WORK/usn.csv" 2>/dev/null || echo 0)"

echo "--- подозрительные имена ---"
grep -iE 'coreupdater|svcHost|svch0st|attacker|PortalGun|\.tmp|AppData' "$WORK/usn.csv" 2>/dev/null | head -20

echo "--- переименования (reason с Rename) ---"
grep -icE 'rename' "$WORK/usn.csv" 2>/dev/null || echo 0

echo "готово: $(date -Is)"
