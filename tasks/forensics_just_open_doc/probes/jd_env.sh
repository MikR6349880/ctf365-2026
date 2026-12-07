#!/bin/bash
set -u
echo "══════════ каталог задачи ══════════"
ls -d /home/kali/cases/forensics_just_open_doc 2>/dev/null && du -sh /home/kali/cases/forensics_just_open_doc
find /home/kali/cases/forensics_just_open_doc -maxdepth 2 -type d 2>/dev/null | head -20
echo "--- стадии ---"
ls -la /home/kali/cases/forensics_just_open_doc/loot 2>/dev/null | head -15
echo "--- логи ---"
ls /home/kali/cases/forensics_just_open_doc/logs 2>/dev/null | head -20
echo
echo "══════════ инструментарий ══════════"
for t in python3 rabin2 ghidra analyzeHeadless olevba zsteg binwalk tshark; do
  printf '%-18s ' "$t"; command -v "$t" 2>/dev/null || echo "нет в PATH"
done
ls /usr/share/ghidra/support/analyzeHeadless 2>/dev/null && echo "  ghidra headless: есть"
python3 -c "
import importlib
for m in ('Cryptodome','zstandard','capstone','unicorn','pefile'):
    try:
        importlib.import_module(m); print('  ',m,'OK')
    except Exception as e: print('  ',m,'НЕТ',e)
"
echo
echo "══════════ сеть ══════════"
echo -n "egress: "; curl -s -m 12 https://api.ipify.org; echo
echo -n "codeby.net доступен: "; curl -sS -m 15 -o /dev/null -w '%{http_code}\n' https://codeby.net/
echo
echo "══════════ ptrace / proxy ══════════"
cat /proc/sys/kernel/yama/ptrace_scope
ip -br addr show tun0 2>/dev/null || echo "tun0 нет (VPN не поднят)"
