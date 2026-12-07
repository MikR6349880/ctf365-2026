#!/usr/bin/env python3
import re
src = open('/home/kali/cases/forensics_just_open_doc/logs/stage3_decomp.c', encoding='utf-8', errors='replace').read()
lines = src.split('\n')
# границы функций
bounds = []
for i, l in enumerate(lines):
    m = re.match(r'/\* ===== (FUN_[0-9a-f]+) @', l)
    if m: bounds.append((i, m.group(1)))
def fn_of(i):
    name = '?'
    for pos, n in bounds:
        if pos <= i: name = n
        else: break
    return name

# собираем присваивания local_<hex> = 0x...; с оффсетами
assign = {}
for i, l in enumerate(lines):
    m = re.match(r'\s*(local_([0-9a-f]+))\s*=\s*(0x[0-9a-f]+)\s*;', l)
    if m:
        fn = fn_of(i)
        off = int(m.group(2), 16)
        val = int(m.group(3), 16)
        assign.setdefault(fn, {})[off] = (val, i+1)

def decode(fn):
    d = assign.get(fn, {})
    if not d: return []
    offs = sorted(d.keys(), reverse=True)   # стек: большие оффсеты = начало буфера
    # группируем подряд идущие оффсеты с шагом 4
    groups = []
    cur = [offs[0]]
    for o in offs[1:]:
        if cur[-1] - o == 4:
            cur.append(o)
        else:
            groups.append(cur); cur = [o]
    groups.append(cur)
    out = []
    for g in groups:
        b = b''
        for o in g:
            v = d[o][0]
            n = (v.bit_length()+7)//8 or 1
            b += v.to_bytes(4, 'little')[:4]
        p = bytes(c ^ ((0xA7+7*i)&0xFF) for i, c in enumerate(b))
        s = p.split(b'\x00')[0]
        if len(s) >= 4 and all(32 <= c < 127 for c in s):
            out.append((g[0], s.decode()))
    return out

for fn in ['FUN_18000d3f0', 'FUN_18000e0e0', 'FUN_180008da0', 'FUN_1800027d0', 'FUN_180003a70']:
    print(f'════ {fn} ════')
    for off, s in decode(fn):
        print(f'  +{off:#x}: {s!r}')
