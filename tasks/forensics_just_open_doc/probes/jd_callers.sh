#!/bin/bash
set -u
L=/home/kali/cases/forensics_just_open_doc/logs/stage3_decomp.c
echo "══════════ кто вызывает FUN_180003a70 (экстрактор маркера) ══════════"
grep -n 'FUN_180003a70' "$L"
echo
echo "══════════ кто вызывает FUN_180001270 (RC4) ══════════"
grep -n 'FUN_180001270' "$L"
echo
echo "══════════ кто вызывает FUN_1800027d0 ══════════"
grep -n 'FUN_1800027d0' "$L" | head
