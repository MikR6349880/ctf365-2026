import numpy as np
base = '/home/kali/cases/crypto_srez_shuma/extract/assets/'
c = np.frombuffer(open(base + 'captures.bin', 'rb').read(), dtype=np.int8).reshape(-1, 352).astype(np.float64)
N = c.shape[0]
a = np.abs(c)
big = a > 25
# центры импульсов: взвешенный центроид кластеров |x|>25
centers = np.full((N, 5), np.nan)
for r in range(N):
    idx = np.where(big[r])[0]
    if len(idx) == 0:
        continue
    groups = np.split(idx, np.where(np.diff(idx) > 3)[0] + 1)
    if len(groups) != 5:
        continue
    for j, g in enumerate(groups):
        p = int(g[np.argmax(a[r, g])])
        if p < 1 or p > 350:
            continue
        l, m, rr = c[r, p - 1], c[r, p], c[r, p + 1]
        den = l - 2 * m + rr
        off = 0.5 * (l - rr) / den if den != 0 else 0.0
        centers[r, j] = p + float(np.clip(off, -0.5, 0.5))
ok = np.all(np.isfinite(centers), axis=1)
print('трасс с 5 импульсами:', ok.sum(), 'из', N)
np.save('/tmp/cs_centers.npy', centers)
np.save('/tmp/cs_ok.npy', ok)
d = np.diff(centers[ok], axis=1)
print('расстояния между импульсами: mean', np.round(d.mean(axis=0), 3), 'std', np.round(d.std(axis=0), 3))
print('центр0: mean/std', centers[ok, 0].mean(), centers[ok, 0].std())
# кусочно-аффинная дескью: номинальные центры = медиана по популяции
nom = np.median(centers[ok], axis=0)
print('номинальные центры', np.round(nom, 2))
grid = np.arange(352, dtype=np.float64)
aligned = np.zeros_like(c)
cnt = 0
for r in range(N):
    if not ok[r]:
        continue
    cp = centers[r]
    # кусочно-линейное отображение nominal->observed по 5 опорам, края экстраполируем
    xp = np.concatenate(([cp[0] - (cp[1] - cp[0])], cp, [cp[4] + (cp[4] - cp[3])]))
    fp = np.concatenate(([nom[0] - (nom[1] - nom[0])], nom, [nom[4] + (nom[4] - nom[3])]))
    obs = np.interp(grid, fp, xp)
    aligned[r] = np.interp(obs, grid, c[r])
    cnt += 1
np.save('/tmp/cs_aligned.npy', aligned.astype(np.float32))
m = aligned[ok].mean(axis=0); s = aligned[ok].std(axis=0)
print('== std после дескью (строки по 16) ==')
for i in range(0, 352, 16):
    print(i, ' '.join(f'{v:5.1f}' for v in s[i:i+16]))
print('выровнено', cnt)
