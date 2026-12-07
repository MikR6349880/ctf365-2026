#!/bin/bash
set -u
L=/home/kali/cases/forensics_just_open_doc/logs/stage3_decomp.c
echo "══════════ FUN_1800027d0: заголовок и первые строки ══════════"
sed -n '1480,1530p' "$L"
echo
echo "══════════ вокруг сборки маркера (2600-2700) ══════════"
sed -n '2600,2700p' "$L"
echo
echo "══════════ какие функции вызывает парсер ══════════"
sed -n '1480,3012p' "$L" | grep -oE 'FUN_[0-9a-f]+' | sort | uniq -c | sort -rn | head -25
