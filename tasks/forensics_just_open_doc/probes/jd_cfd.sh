#!/bin/bash
set -u
L=/home/kali/cases/forensics_just_open_doc/logs/stage3_decomp.c
echo "════ вызовы FUN_18000cfd0 ════"
grep -n 'FUN_18000cfd0' "$L" | head
echo
echo "════ тело FUN_18000cfd0 ════"
awk '/===== FUN_18000cfd0/{f=1} f{print; n++} n>80{exit}' "$L"
echo
echo "════ кто вызывает FUN_1800068d0 (HTTP) и что рядом ════"
grep -n 'FUN_1800068d0\|FUN_180005540' "$L" | head -12
