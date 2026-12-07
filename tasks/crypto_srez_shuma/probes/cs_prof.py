import numpy as np
base = '/home/kali/cases/crypto_srez_shuma/extract/assets/'
c = np.frombuffer(open(base + 'captures.bin', 'rb').read(), dtype=np.int8).reshape(-1, 352).astype(np.float64)
m = c.mean(axis=0); s = c.std(axis=0)
print('== mean по отсчётам (строки по 16) ==')
for i in range(0, 352, 16):
    print(i, ' '.join(f'{v:6.1f}' for v in m[i:i+16]))
print('== std по отсчётам ==')
for i in range(0, 352, 16):
    print(i, ' '.join(f'{v:6.1f}' for v in s[i:i+16]))
a = np.abs(c)
big = a > 25
cnt = big.sum(axis=1)
import collections
print('== число импульсов |x|>25 на трассу ==', sorted(collections.Counter(cnt.tolist()).items())[:12])
pos = np.argmax(a, axis=1)
print('== argmax|.| распределение (топ-20) ==', sorted(collections.Counter(pos.tolist()).items(), key=lambda kv: -kv[1])[:20])
print('== первые 6 трасс: индексы |x|>25 ==')
for r in range(6):
    print(r, np.where(big[r])[0].tolist())
print('== трасса 0 целиком ==')
print(c[0].astype(int).tolist())
