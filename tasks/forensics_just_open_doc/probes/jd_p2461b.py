#!/usr/bin/env python3
import re, html
d = open('/home/kali/cases/forensics_just_open_doc/dd2/main.html', encoding='utf-8', errors='replace').read()
i = d.find('data-lb-id="profile-post-2461"')
j = d.find('<article class="message-body">', i)
print("article на смещении:", j)
seg = d[j:j+6000]
print("══════════ СЫРОЕ содержимое article ══════════")
print(seg[:4000])
print("\n══════════ как текст ══════════")
end = seg.find('</article>')
body = seg[:end] if end > 0 else seg
txt = html.unescape(re.sub(r'<[^>]+>', '\n', body))
print(re.sub(r'\n{2,}', '\n', txt).strip()[:2000])
print("\n══════════ все ссылки/атрибуты внутри ══════════")
for m in re.finditer(r'(href|src|data-[a-z-]+)="([^"]{2,200})"', body):
    print("  ", m.group(1), "=", m.group(2)[:160])
