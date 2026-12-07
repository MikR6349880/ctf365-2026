#!/usr/bin/env python3
import re, html, base64
d = open('/tmp/panel.html', encoding='utf-8', errors='replace').read()
print('длина:', len(d))
print('\n════ заголовки карточек ════')
for m in re.finditer(r'class="card-header"[^>]*>(.*?)</div>', d, re.S):
    t = re.sub(r'<[^>]+>', ' ', m.group(1))
    print(' ', re.sub(r'\s+', ' ', html.unescape(t)).strip()[:120])
print('\n════ code-box ════')
boxes = re.findall(r'class="code-box"[^>]*>(.*?)</div>', d, re.S)
print('количество:', len(boxes))
for i, b in enumerate(boxes[:6]):
    t = html.unescape(re.sub(r'<[^>]+>', '', b)).strip()
    print(f'── box {i}: {len(t)} симв')
    print('  ', t[:300])
print('\n════ длинные base64-подобные строки ════')
blobs = re.findall(r'[A-Za-z0-9+/]{200,}={0,2}', d)
print('количество:', len(blobs))
for i, b in enumerate(blobs[:5]):
    print(f'── blob {i}: {len(b)} симв, начало {b[:60]}')
    try:
        raw = base64.b64decode(b + '=' * (-len(b) % 4))
        print('   декодировано:', len(raw), 'байт, начало:', raw[:40].hex())
        open(f'/tmp/blob{i}.bin', 'wb').write(raw)
    except Exception as e:
        print('   не base64:', e)
print('\n════ таблицы: заголовки ════')
for m in re.finditer(r'<th[^>]*>(.*?)</th>', d, re.S):
    print(' ', re.sub(r'<[^>]+>', '', m.group(1)).strip()[:60])
