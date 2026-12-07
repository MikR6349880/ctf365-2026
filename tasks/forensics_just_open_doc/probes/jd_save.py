#!/usr/bin/env python3
import re, html, base64, os
d = open('/tmp/panel.html', encoding='utf-8', errors='replace').read()
os.makedirs('/home/kali/cases/forensics_just_open_doc/c2', exist_ok=True)
b = re.search(r'[A-Za-z0-9+/]{200,}={0,2}', d).group(0)
raw = base64.b64decode(b + '=' * (-len(b) % 4))
open('/home/kali/cases/forensics_just_open_doc/c2/screenshot.png', 'wb').write(raw)
print('скриншот сохранён:', len(raw), 'байт')

print('\n════ таблица финансовых данных ════')
rows = re.findall(r'<tr[^>]*>(.*?)</tr>', d, re.S)
for r in rows:
    cells = re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, re.S)
    txt = [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', c))).strip() for c in cells]
    if any(txt):
        print(' | '.join(txt)[:220])
print('\n════ текст карточки финансовых данных ════')
i = d.find('Перехваченные финансовые данные')
seg = d[i:i+6000]
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', seg)))
print(t[:1500])
