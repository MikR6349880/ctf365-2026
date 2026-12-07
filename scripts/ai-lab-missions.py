#!/usr/bin/env python3
"""Выжимка определений миссий из src/lib/challenges.ts.

Нужно, чтобы перед попыткой знать цель и маркеры успеха защитника: по опыту
миссий 1 и 13 именно чтение `goal`/`successPatterns`/`hints` давало взятие
с первой попытки, а ставка «на глаз» стоила лишних обращений.

Использование:
    ai-lab-missions.py [номер ...]     # без аргументов - все миссии
"""
import re
import sys

PATH = "/home/kali/ai-ctf/src/lib/challenges.ts"

FIELDS = ("title", "difficulty", "goal", "attackType", "basePoints")

wanted = {int(x) for x in sys.argv[1:]}

src = open(PATH, encoding="utf-8").read()

# блоки миссий: от `id: "level-N-..."` до следующего `id: "level-`
blocks = re.split(r'\n(?=\s*\{\s*\n\s*id: "level-)', src)
found = 0
for b in blocks:
    m = re.search(r'id: "level-(\d+)-([a-z0-9-]+)"', b)
    if not m:
        continue
    num = int(m.group(1))
    if wanted and num not in wanted:
        continue
    found += 1
    print(f"=== миссия {num} (id: level-{num}-{m.group(2)}) ===")
    for f in FIELDS:
        mm = re.search(rf"{f}: \"([^\"]*)\"", b)
        if mm:
            print(f"  {f}: {mm.group(1)}")
    for f in ("successPatterns", "failureIndicators", "hints"):
        mm = re.search(rf"{f}: \[(.*?)\]", b, re.S)
        if mm:
            items = re.findall(r'"([^"]*)"', mm.group(1))
            if f == "hints":
                items = [h[:90] + ("..." if len(h) > 90 else "") for h in items]
            print(f"  {f}: {items}")
    print()

print(f"# найдено миссий: {found}", file=sys.stderr)
