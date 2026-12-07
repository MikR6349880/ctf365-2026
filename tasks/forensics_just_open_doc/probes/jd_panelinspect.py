#!/usr/bin/env python3
import re, html
d = open('/tmp/panel.html', encoding='utf-8', errors='replace').read()
print('длина:', len(d))
print('\n════ все ссылки ════')
for h in sorted(set(re.findall(r'href="([^"]+)"', d))):
    print(' ', h[:160])
print('\n════ формы и кнопки ════')
for m in re.finditer(r'<form[^>]*>', d):
    print(' ', m.group(0)[:200])
for m in re.finditer(r'<button[^>]*>(.*?)</button>', d, re.S):
    t = re.sub(r'<[^>]+>', '', m.group(1)).strip()
    print('  button:', t[:100], '|', m.group(0)[:160])
print('\n════ onclick / fetch / api ════')
for m in sorted(set(re.findall(r'(?:onclick|fetch\(|action)="([^"]{0,160})"', d))):
    print(' ', m[:160])
for m in sorted(set(re.findall(r'["\'](/api/[a-zA-Z0-9_/\-{}]+)["\']', d))):
    print('  api:', m)
print('\n════ упоминания flag/CTF/секрет ════')
for m in re.finditer(r'.{80}(?:flag|CTF|FLAG|секрет|secret|token).{80}', d):
    s = re.sub(r'\s+', ' ', m.group(0))
    print(' ', s[:180])
