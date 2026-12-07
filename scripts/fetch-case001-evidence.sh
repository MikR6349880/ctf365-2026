#!/bin/bash
# Скачивание улик DFIR Madness Case 001 в Kali (трафик идёт через туннель,
# поэтому качаем именно здесь, а не на хосте Windows).
#
# Порядок — по возрастанию размера: мелкие артефакты должны появиться раньше,
# чтобы разбор памяти и автозагрузки не ждал 6-гигабайтный образ диска.
#
# После каждого файла: контрольная сумма и .done-маркер, чтобы забирающий
# со стороны Windows скрипт видел готовность и удалял файл из гостя.
set -u

BASE=https://dfirmadness.com/case001
DIR=/home/kali/ctf-dl
mkdir -p "$DIR"

FILES=(
  DC01-autorunsc.zip
  DESKTOP-SDN1RPT-autorunsc.zip
  DC01-ProtectedFiles.zip
  DC01-pagefile.zip
  DC01-memory.zip
  DESKTOP-SDN1RPT-memory.zip
  DC01-E01.zip
  DESKTOP-E01.zip
)

echo "start: $(date -Is)"
for f in "${FILES[@]}"; do
  out="$DIR/$f"
  if [ -f "$out.done" ]; then
    echo "skip $f (already done)"
    continue
  fi
  # удаление старого неполного файла: докачка без --continue-at-paste здесь
  # специально не используется — сервер отдачи не отдаёт Accept-Ranges
  rm -f "$out"
  printf 'get %s ... ' "$f"
  code=$(curl -sSL -m 14400 --retry 3 --retry-delay 10 \
               -o "$out" -w '%{http_code} %{size_download} %{time_total}s %{speed_download}B/s' \
               "$BASE/$f")
  echo "$code"
  if [ -s "$out" ]; then
    sha256sum "$out" > "$out.sha256"
    touch "$out.done"
    echo "  sha256: $(cut -d' ' -f1 "$out.sha256")"
  else
    echo "  FAILED: $f — пусто, продолжаем со следующим"
  fi
done
echo "finish: $(date -Is)"
