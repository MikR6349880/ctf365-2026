#!/bin/bash
set -u
L=/home/kali/cases/forensics_just_open_doc/logs/stage3_decomp.c
echo "══════════ заголовки функций (первые 40) ══════════"
grep -n '===== FUN_' "$L" | head -40
echo
echo "══════════ поиск константы маркера BRG_HEH_ ══════════"
grep -n '87998f8b\|e3f2fce5\|0x87998f8be3f2fce5' "$L" | head
echo
echo "══════════ все строковые константы, похожие на маркеры ══════════"
grep -nE 'local_108 = 0x|local_100 = 0x|local_fc = 0x' "$L" | head -20
