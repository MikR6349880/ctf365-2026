import re, struct
src = open('/tmp/stage3_decomp.c', encoding='utf-8', errors='replace').read().splitlines()
pat = re.compile(r'=\s*(0x[0-9a-f]{8,16});\s*$')
blocks = []
cur = []
last = -10
for n, line in enumerate(src):
    m = pat.match(line)
    if m:
        if n - last > 6 and cur:
            blocks.append(cur)
            cur = []
        cur.append((n, int(m.group(1), 16)))
        last = n
    else:
        if cur and n - last > 6:
            blocks.append(cur)
            cur = []
if cur:
    blocks.append(cur)
seen = set()
for b in blocks:
    raw = b''.join(struct.pack('<I' if v <= 0xFFFFFFFF else '<Q', v) for _, v in b)
    for start in (0,):
        dec = bytes(c ^ ((0xA7 + 7 * i) & 0xFF) for i, c in enumerate(raw))
        txt = dec.rstrip(b'\x00')
        if len(txt) >= 6 and sum(32 <= c < 127 for c in txt) / len(txt) > 0.92:
            s = txt.decode()
            if s not in seen:
                seen.add(s)
                print(f'L{b[0][0]}: {s}')
print('total', len(seen))
