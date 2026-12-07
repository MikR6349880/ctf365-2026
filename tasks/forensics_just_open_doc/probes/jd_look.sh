#!/bin/bash
set -u
L=/home/kali/cases/forensics_just_open_doc/logs
echo "══════════ размеры логов ══════════"
wc -l "$L"/stage3_decomp.c "$L"/ghidra_s3.txt "$L"/rest.txt "$L"/stage3_ascii.txt 2>/dev/null
echo
echo "══════════ ERR_DD / маркеры / dead drop ══════════"
grep -n 'ERR_DD\|ERR_MARKER\|ERR_DEC\|ERR_LEN\|DeadDrop\|dead_drop\|DD_' "$L"/stage3_decomp.c "$L"/rest.txt "$L"/stage3_ascii.txt 2>/dev/null | head -25
echo
echo "══════════ список функций в декомпиляции ══════════"
grep -oE '^(void|undefined8|long|int|char|bool|ulong|uint|short|byte|undefined)[^;{]*FUN_[0-9a-f]+\(' "$L"/stage3_decomp.c 2>/dev/null | head -30
echo
echo "══════════ все имена FUN_ ══════════"
grep -oE 'FUN_[0-9a-f]+' "$L"/stage3_decomp.c 2>/dev/null | sort -u | head -40
echo
echo "══════════ строки с AES/RC4/BCrypt в декомпиляции ══════════"
grep -n 'BCrypt\|AES\|RC4\|Crypt\|SHA256\|sha256' "$L"/stage3_decomp.c 2>/dev/null | head -20
