#!/bin/bash
set -u
L=/home/kali/cases/forensics_just_open_doc/logs/stage3_decomp.c
echo "══════════ FUN_180008da0: порядок строк конфигурации ══════════"
sed -n '8112,8200p' "$L"
echo
echo "══════════ FUN_1800027d0: первые 60 строк тела ══════════"
sed -n '1600,1680p' "$L"
