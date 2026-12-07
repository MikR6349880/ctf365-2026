#!/bin/bash
set -u
L=/home/kali/cases/forensics_just_open_doc/logs/stage3_decomp.c
echo "════ FUN_18000d3f0: начало (откуда данные) ════"
sed -n '12074,12140p' "$L"
echo
echo "════ перед вызовом расшифровки (12380-12480) ════"
sed -n '12380,12480p' "$L" | grep -nE 'local_1c8|local_1e0|local_118|FUN_|HTTP|Internet|Read|len|0x' | head -40
