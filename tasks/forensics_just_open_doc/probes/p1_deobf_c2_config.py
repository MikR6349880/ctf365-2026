#!/usr/bin/env python3
# Конечная сборка конфигурации C2 из FUN_180008da0.
# Прежняя ошибка: capstone печатает маленькие смещения десятичными ([rbp - 9]), регэксп требовал 0x.
import re
import struct
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

raw = open('/home/kali/cases/forensics_just_open_doc/loot/stage3.exe', 'rb').read()
md = Cs(CS_ARCH_X86, CS_MODE_64)
START = 0x180008da0
off = 0x400 + (START - 0x180001000)
insns = list(md.disasm(raw[off:off + 0x190], START))

CALLS = {0x18000cf40: 47, 0x18000cd40: 64, 0x18000cbb0: 33, 0x180008290: 4}
NAMES = {0x18000cf40: 'cf40', 0x18000cd40: 'cd40', 0x18000cbb0: 'cbb0', 0x180008290: '8290'}
rule = lambda i: (0xA7 + 7 * i) & 0xFF


def parse_disp(s):
    s = s.replace(' ', '')
    sign = -1 if s[0] == '-' else 1
    num = s[1:]
    val = int(num, 16) if num.lower().startswith('0x') else int(num, 10)
    return sign * val


pending = {}
results = []
for ins in insns:
    if ins.mnemonic == 'mov':
        m = re.match(r'(byte|word|dword|qword) ptr \[(?:rbp|rsp) ([-+] [0-9a-fA-Fx]+)\], (0x[0-9a-f]+)$', ins.op_str)
        if m:
            w = {'byte': 1, 'word': 2, 'dword': 4, 'qword': 8}[m.group(1)]
            disp = parse_disp(m.group(2))
            val = int(m.group(3), 16)
            for k in range(w):
                pending[disp + k] = (val >> (8 * k)) & 0xFF
            continue
    if ins.mnemonic == 'call':
        m = re.match(r'0x([0-9a-f]+)$', ins.op_str.strip())
        if not m:
            continue
        addr = int(m.group(1), 16)
        if addr in CALLS:
            n = CALLS[addr]
            lo = min(pending)
            buf = bytes(pending.get(lo + i, 0) for i in range(n))
            dec = bytes(buf[i] ^ rule(i) for i in range(n))
            pr = sum(1 for c in dec if 32 <= c < 127) / n
            print('%-5s len=%2d собрано=%2d печатн=%.2f -> %r' % (NAMES[addr], n, len(pending), pr,
                                                                  dec.decode('latin-1')))
            results.append(dec)
            pending = {}

print('\n=== склейка конфигурации ===')
cfg = b'|'.join(results)
print(cfg.decode('latin-1'))
m = re.search(rb'CTF365\{[^}]{1,200}\}', cfg)
print('\nфлаг:', m.group(0).decode() if m else 'нет')
