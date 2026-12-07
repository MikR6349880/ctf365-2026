#!/usr/bin/env bash
# Поиск time-stomping по выводу fls -m.
#
# Смысл: у одной записи MFT время хранится в двух атрибутах.
#   $STANDARD_INFORMATION (attr 128) — показывает проводник и его может менять приложение;
#   $FILE_NAME            (attr 48)  — пишется ядром при создании/переименовании и
#                                    подтасовать его обычной операцией нельзя.
# Расхождение между ними — и есть признак подтасовки времени.
#
# Использование: compare-si-fn.sh <файл вывода fls -m> [порог_секунд]

set -u
macfile="${1:?нужен файл с выводом fls -m}"
threshold="${2:-86400}"

awk -F'|' -v thr="$threshold" '
NF > 10 {
  split($3, a, "-"); attr = a[2]              # 128 = $SI, 48 = $FN
  path = $2; sub(/ \(\$FILE_NAME\)$/, "", path)
  # времена: ctime atime mtime dtime
  c = $8 + 0; m = $10 + 0
  if (attr == 128) { si_c[path] = c; si_m[path] = m }
  if (attr == 48)  { fn_c[path] = c; fn_m[path] = m }
}
END {
  for (p in si_c) {
    if (!(p in fn_c)) continue
    dc = si_c[p] - fn_c[p]; if (dc < 0) dc = -dc
    dm = si_m[p] - fn_m[p]; if (dm < 0) dm = -dm
    if (dc > thr || dm > thr)
      printf "CREATED si=%d fn=%d | MODIFIED si=%d fn=%d | %s\n",
             si_c[p], fn_c[p], si_m[p], fn_m[p], p
  }
}' "$macfile" | sort -t= -k2 -n
