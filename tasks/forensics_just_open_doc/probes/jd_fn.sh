#!/bin/bash
set -u
L=/home/kali/cases/forensics_just_open_doc/logs/stage3_decomp.c
echo "══════════ кто вызывает сборщик конфигурации FUN_180008da0 ══════════"
grep -n 'FUN_180008da0' "$L" | head -20
echo
echo "══════════ размеры функций (по числу строк между заголовками) ══════════"
python3 - <<'PY'
import re
src = open('/home/kali/cases/forensics_just_open_doc/logs/stage3_decomp.c', encoding='utf-8', errors='replace').read()
lines = src.split('\n')
heads = [(i, l) for i, l in enumerate(lines) if re.match(r'^[A-Za-z_][\w \t\*\(\)\[\]]*FUN_[0-9a-f]+\(', l)]
sizes = []
for k, (i, l) in enumerate(heads):
    end = heads[k+1][0] if k+1 < len(heads) else len(lines)
    name = re.search(r'(FUN_[0-9a-f]+)', l).group(1)
    sizes.append((end - i, name, i+1))
sizes.sort(reverse=True)
print("самые крупные функции:")
for n, name, ln in sizes[:15]:
    print(f"  {name}  строк={n}  с строки {ln}")
PY
echo
echo "══════════ функции, где встречается 0x2a51 (IV из конфигурации) ══════════"
grep -n '0x2a51\|0x5105\|0x0c05\|0x8814\|0xc0ef' "$L" | head -10
echo
echo "══════════ где собирается URL (codeby) ══════════"
grep -n '0x68\|0x74\|0x74\|0x70' "$L" | head -3
grep -n 'FUN_180008da0\|FUN_180008' "$L" | head -20
