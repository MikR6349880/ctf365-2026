#!/bin/bash
B=http://89.108.127.99:8099
L=/media/sf_SharedForVM/out
echo "=== feroxbuster (текущий срез) ==="
tail -n 25 "$L/ferox_kvarts.run" 2>/dev/null
echo "--- найденное ---"
grep -av '^#' "$L/ferox_kvarts.txt" 2>/dev/null | head -40
echo
echo "=== драйвер: финал фазы B ==="
tail -n 12 "$L/quartz_drive.log"
echo
echo "=== перебор идентификаторов архивных квитанций ==="
W=$L/rcp_ids.txt
python3 - <<'PY'
w = open('/media/sf_SharedForVM/out/rcp_ids.txt','w')
n = 0
for month in ('2609','2610','2611','2612'):
    for seq in range(1, 121):
        for fmt in (f'RCP-{month}-{seq:03d}', f'RCP-{month}-{seq}'):
            w.write(fmt + '\n'); n += 1
for seq in range(1, 61):
    w.write(f'INC-2610-{seq:03d}\n'); n += 1
w.write('RCP-2610-047\nRCP-CURRENT\nRCP-LATEST\n')
w.close(); print('строк:', n)
PY
ffuf -w "$W" -u "$B/api/snapshots/FUZZ" -mc 200 -t 4 -rate 4 -s -o "$L/rcp_ffuf.json" 2>&1 | tail -5
echo "код 200 по идентификаторам:"
python3 - <<'PY'
import json
try:
    d=json.load(open('/media/sf_SharedForVM/out/rcp_ffuf.json'))
    for r in d.get('results',[]):
        print(r['url'], len(r['body']))
except Exception as e:
    print('нет json:', e)
PY
