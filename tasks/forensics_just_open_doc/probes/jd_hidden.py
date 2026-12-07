#!/usr/bin/env python3
import re, html, base64
d = open('/tmp/panel2.html', encoding='utf-8', errors='replace').read()
print('длина', len(d))
print('════ script-теги ════')
for m in re.finditer(r'<script[^>]*>(.*?)</script>', d, re.S):
    t = m.group(1).strip()
    print(' ', t[:300])
print('════ application/json / data- ════')
for m in re.finditer(r'(application/json|data-[a-z-]+="[^"]{0,120}")', d):
    print(' ', m.group(0)[:140])
print('════ комментарии ════')
for m in re.finditer(r'<!--(.*?)-->', d, re.S):
    print(' ', m.group(1).strip()[:200])
print('════ все строки с = или : похожие на ключ/флаг ════')
for m in re.finditer(r'[A-Za-z_]{3,20}\s*[:=]\s*["\']?[A-Za-z0-9_\-{}]{8,80}', d):
    s = m.group(0)
    if any(w in s.lower() for w in ('flag','secret','key','token','pass','ctf')):
        print(' ', s[:120])
