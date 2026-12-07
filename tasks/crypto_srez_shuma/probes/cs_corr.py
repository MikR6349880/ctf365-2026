import numpy as np
base = '/home/kali/cases/crypto_srez_shuma/extract/assets/'
a = np.load('/tmp/cs_aligned.npy')
ok = np.load('/tmp/cs_ok.npy')
tags = np.frombuffer(open(base + 'session_tags.bin', 'rb').read(), dtype=np.uint8)
burst_of = np.repeat(np.arange(540), 192)
pilots = (25, 93, 163, 233, 303)
rows = np.where(ok & (tags[burst_of] == 158))[0]
V = a[rows].astype(np.float64)
sd = V.std(axis=0)
cand = [i for i in range(352) if sd[i] > 5.0 and all(abs(i - q) > 5 for q in pilots)]
L = V[:, cand]
Lc = L - L.mean(axis=0)
Lc /= Lc.std(axis=0)
C = (Lc.T @ Lc) / len(rows)
np.save('/tmp/cs_corr48.npy', C)
np.save('/tmp/cs_cand48.npy', np.array(cand))
print('кандидаты:', cand)
hi = []
for x in range(48):
    for y in range(x + 1, 48):
        if abs(C[x, y]) > 0.5:
            hi.append((abs(C[x, y]), cand[x], cand[y], C[x, y]))
hi.sort(reverse=True)
print('пар с |corr|>0.5:', len(hi))
for v, u, w, c in hi[:40]:
    print(f'  {u}-{w}: {c:+.3f}')
print('строки с максимальным |corr| вне диагонали:')
for x in range(48):
    r = np.abs(C[x]).copy()
    r[x] = 0
    j = int(np.argmax(r))
    print(f'  {cand[x]}: max|corr|={C[x, j]:+.3f} с {cand[j]}')
