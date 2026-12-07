import collections, struct
import numpy as np
base = '/home/kali/cases/crypto_srez_shuma/extract/assets/'
t = open(base + 'session_tags.bin', 'rb').read()
print('tags len', len(t), 'distinct', sorted(collections.Counter(t).items()))
p = np.frombuffer(open(base + 'probes.bin', 'rb').read(), dtype=np.uint8).reshape(-1, 16)
c = np.frombuffer(open(base + 'captures.bin', 'rb').read(), dtype=np.int8).reshape(-1, 352)
print('probes', p.shape, 'captures', c.shape)
print('probe0', bytes(p[0]).hex(), 'probe1', bytes(p[1]).hex())
print('cap0 head', c[0][:24].tolist())
print('cap0 tail', c[0][-16:].tolist())
print('global mean/std', float(c.mean()), float(c.std()))
tags = np.frombuffer(t, dtype=np.uint8)
for code in sorted(set(tags.tolist())):
    idx = np.where(tags == code)[0]
    rows = np.concatenate([np.arange(i * 192, (i + 1) * 192) for i in idx])
    sub = c[rows]
    print('code', code, 'bursts', len(idx), 'mean', round(float(sub.mean()), 3), 'std', round(float(sub.std()), 3),
          'colmean[:8]', np.round(sub.mean(axis=0)[:8], 2).tolist())
print('per-sample mean head', np.round(c.mean(axis=0)[:40], 2).tolist())
print('per-sample std head', np.round(c.std(axis=0)[:40], 2).tolist())
