#!/usr/bin/env python3
import re, html
d = open('/tmp/panel.html', encoding='utf-8', errors='replace').read()
forms = re.findall(r'<form[^>]*action="([^"]+)"[^>]*>(.*?)</form>', d, re.S)
print('форм:', len(forms))
for i, (action, body) in enumerate(forms):
    inputs = re.findall(r'<input[^>]*>', body)
    btn = re.search(r'<button[^>]*class="([^"]*)"', body)
    label = re.findall(r'<(?:h\d|label|div|span)[^>]*>([^<]{3,80})</', body)
    print(f'\n── форма {i}: class={btn.group(1) if btn else "?"}')
    for inp in inputs:
        name = re.search(r'name="([^"]*)"', inp)
        val = re.search(r'value="([^"]*)"', inp)
        typ = re.search(r'type="([^"]*)"', inp)
        print(f'   input {typ.group(1) if typ else "?"} name={name.group(1) if name else "?"} value={html.unescape(val.group(1))[:120] if val else ""}')
    # текст рядом (заголовок карточки перед формой)
    pos = d.find(body)
    before = d[max(0, pos-600):pos]
    heads = re.findall(r'>([^<>]{4,90})<', before)
    print('   контекст:', [html.unescape(h).strip() for h in heads[-4:]])
