#!/usr/bin/env python3
"""Сплошной поиск XOR-строк по расписанию 0xA7+7i во всей третьей стадии.
Ищем маркеры мёртвого ящика и формат его разбора."""
import re, sys

P = '/home/kali/cases/forensics_just_open_doc/loot/stage3.exe'
d = open(P, 'rb').read()
print('размер:', len(d))

def sched(i, base=0xA7, step=7):
    return (base + step * i) & 0xFF

def scan(base, step, minlen=6, maxlen=200):
    out = []
    n = len(d)
    for off in range(n):
        buf = bytearray()
        for i in range(maxlen):
            if off + i >= n:
                break
            c = d[off + i] ^ sched(i, base, step)
            if 32 <= c < 127:
                buf.append(c)
            else:
                break
        if len(buf) >= minlen:
            out.append((off, bytes(buf).decode('ascii')))
    return out

hits = scan(0xA7, 7)
# убираем вложенные (оставляем самые длинные на стартовом смещении)
print(f'найдено строк (0xA7+7i, >=6): {len(hits)}')
seen = set()
uniq = []
for off, s in hits:
    if s in seen:
        continue
    seen.add(s)
    uniq.append((off, s))
print(f'уникальных: {len(uniq)}')
print('\n══════════ все уникальные строки ══════════')
for off, s in sorted(uniq, key=lambda x: x[0]):
    print(f'  {off:#08x}  {s}')
