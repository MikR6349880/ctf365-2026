#!/usr/bin/env python3
"""Декодировать ВСЕ строки, собираемые из immediates в декомпиляции третьей стадии.

Правило из конфигурации: out[i] = in[i] ^ ((0xA7 + 7*i) & 0xff).
Ищем массивы вида local_XXX[i] = 0xNN; и скаляры local_XXX = 0xNNNNNNNN;
(маленький конец), восстанавливаем байты и декодируем.
"""
import re, collections

SRC = '/home/kali/cases/forensics_just_open_doc/logs/stage3_decomp.c'
src = open(SRC, encoding='utf-8', errors='replace').read()
lines = src.split('\n')

# границы функций, чтобы подписать, где найдена строка
heads = []
for i, l in enumerate(lines):
    m = re.match(r'^[A-Za-z_][\w \t\*\(\)\[\]]*?(FUN_[0-9a-f]+)\(', l)
    if m:
        heads.append((i, m.group(1)))
def fn_of(i):
    name = '?'
    for pos, n in heads:
        if pos <= i:
            name = n
        else:
            break
    return name

def dec(b):
    return bytes(c ^ ((0xA7 + 7 * k) & 0xFF) for k, c in enumerate(b))

arrays = collections.defaultdict(dict)   # (fn, var) -> {index: byte}
scalars = []                             # (fn, var, value, line)

pat_idx = re.compile(r'^\s*(local_[0-9a-f]+|auStack_[0-9a-f]+|uStack_[0-9a-f]+)\[(0x[0-9a-f]+|\d+)\]\s*=\s*(0x[0-9a-f]+|\d+)\s*;')
pat_arr = re.compile(r'^\s*(local_[0-9a-f]+|auStack_[0-9a-f]+)\s*=\s*(0x[0-9a-f]+)\s*;')
pat_cat = re.compile(r'CONCAT\d+\([^,]*,\s*(0x[0-9a-f]+)\)')

for i, l in enumerate(lines):
    fn = fn_of(i)
    m = pat_idx.match(l)
    if m:
        var, idx, val = m.group(1), int(m.group(2), 0), int(m.group(3), 0)
        if val <= 0xFF:
            arrays[(fn, var)][idx] = val
        continue
    m = pat_arr.match(l)
    if m:
        var, val = m.group(1), int(m.group(2), 0)
        scalars.append((fn, var, val, i + 1))

print(f'массивов immediates: {len(arrays)}, скалярных присваиваний: {len(scalars)}')

def printable(b):
    return all(32 <= c < 127 or c == 0 for c in b) and sum(1 for c in b if 32 <= c < 127) >= max(4, len(b) - 1)

out = []
for (fn, var), d in arrays.items():
    if not d:
        continue
    n = max(d) + 1
    b = bytes(d.get(i, 0) for i in range(n))
    p = dec(b)
    if printable(p):
        s = p.split(b'\x00')[0].decode('ascii', 'replace')
        if len(s) >= 4:
            out.append((fn, var, s, 'array'))

for fn, var, val, ln in scalars:
    if val == 0:
        continue
    b = val.to_bytes((val.bit_length() + 7) // 8, 'little')
    p = dec(b)
    if printable(p):
        s = p.split(b'\x00')[0].decode('ascii', 'replace')
        if len(s) >= 3:
            out.append((fn, var, s, f'scalar@{ln}'))

print(f'декодировано строк: {len(out)}')
print('\n══════════ ВСЕ СТРОКИ ══════════')
seen = set()
for fn, var, s, kind in out:
    if s in seen:
        continue
    seen.add(s)
    print(f'  {fn:18s} {var:16s} {kind:12s} {s!r}')
