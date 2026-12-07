#!/bin/bash
set -u
L=/home/kali/cases/forensics_just_open_doc/logs
echo "══════════ маркеры в расшифрованных строках ══════════"
grep -n 'SIKN\|CALIB\|BRG_HEH\|HRT_GB\|R2GUL\|BEGIN\|tb01\|DD_\|ERR_' "$L"/stage3_ascii.txt | head -30
echo
echo "══════════ все строки, похожие на теги/протокол ══════════"
grep -nE '^[0-9a-f]+:|###|\$\$\$|\[|\]' "$L"/stage3_ascii.txt | head -40
echo
echo "══════════ FUN_180009200: начало ══════════"
awk '/FUN_180009200\(/{f=1} f{print; n++} n>90{exit}' "$L"/stage3_decomp.c
echo
echo "══════════ где встречается 0xa7 (XOR-расписание) ══════════"
grep -c '0xa7' "$L"/stage3_decomp.c
grep -n '0xa7' "$L"/stage3_decomp.c | head -12
