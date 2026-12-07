import numpy as np
a = np.load('/tmp/cs_aligned.npy')
ok = np.load('/tmp/cs_ok.npy')
V = a[np.where(ok)[0]].astype(np.float64)
sd = V.std(axis=0)
pilots = (25, 93, 163, 233, 303)
import collections
bins = collections.Counter()
for i in range(352):
    if any(abs(i - q) <= 6 for q in pilots):
        bins['pilot'] += 1
    elif sd[i] < 2.6:
        bins['bg<2.6'] += 1
    elif sd[i] < 3.2:
        bins['2.6-3.2'] += 1
    elif sd[i] < 4.6:
        bins['3.2-4.6'] += 1
    elif sd[i] < 5.5:
        bins['4.6-5.5'] += 1
    else:
        bins['>5.5'] += 1
print('популяции отсчётов:', dict(bins))
mask = (sd > 3.2) & (sd < 4.6)
for q in pilots:
    mask[max(0, q - 6):q + 7] = False
clusters = []
j = 0
while j < 352:
    if mask[j]:
        k = j
        while k + 1 < 352 and mask[k + 1]:
            k += 1
        clusters.append((j, k))
        j = k + 1
    else:
        j += 1
print('кластеров в 3.2-4.6:', len(clusters))
print('размеры:', [k - j + 1 for j, k in clusters])
print('центры:', [round((j + k) / 2, 1) for j, k in clusters])
np.save('/tmp/cs_clusters2.npy', np.array(clusters))
