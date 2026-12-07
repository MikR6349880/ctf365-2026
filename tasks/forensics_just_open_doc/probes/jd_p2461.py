#!/usr/bin/env python3
import re, html
d = open('/home/kali/cases/forensics_just_open_doc/dd2/main.html', encoding='utf-8', errors='replace').read()
i = d.find('data-lb-id="profile-post-2461"')
print("смещение:", i)
seg = d[max(0, i-2000):i+9000]
# убрать скрипты/стили, показать разметку
seg = re.sub(r'<script.*?</script>', '', seg, flags=re.S)
print("══════════ сырая разметка вокруг post-2461 ══════════")
print(seg[:6000])
