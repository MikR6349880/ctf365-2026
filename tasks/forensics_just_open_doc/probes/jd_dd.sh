#!/bin/bash
set -u
B=https://codeby.net
N=zerros.210797
W=/home/kali/cases/forensics_just_open_doc/dd2; mkdir -p $W
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
echo "══════════ все страницы профиля (с -L) ══════════"
for p in "" "page-2/" "page-3/" "page-4/" "page-5/" "about/" "recent-content/" "latest-activity/"; do
  f=$W/$(echo "${p:-main}" | tr '/' '_').html
  code=$(curl -sSL -m 30 -A "$UA" -o "$f" -w '%{http_code}' "$B/members/$N/$p")
  echo "  /$p -> HTTP $code, $(wc -c < "$f") байт, постов: $(grep -ac 'data-lb-id="profile-post-' "$f")"
  sleep 1.2
done
echo
echo "══════════ сколько всего постов и какие маркеры ══════════"
python3 - <<'PY'
import re, glob, html, collections
seen = {}
for fn in sorted(glob.glob('/home/kali/cases/forensics_just_open_doc/dd2/*.html')):
    d = open(fn, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'data-lb-id="profile-post-(\d+)"', d):
        pid = m.group(1)
        seg = d[m.start():m.start()+20000]
        cap = re.search(r'data-lb-caption-desc="([^"]+)"', seg)
        art = re.search(r'<article class="message-body">(.*?)</article>', seg, re.S)
        txt = html.unescape(re.sub(r'<[^>]+>', '', art.group(1))) if art else ''
        txt = re.sub(r'[ \t]+', ' ', txt).strip()
        if pid not in seen:
            seen[pid] = (html.unescape(cap.group(1)) if cap else '?', txt)
print(f"уникальных постов: {len(seen)}")
for pid in sorted(seen, key=int):
    cap, txt = seen[pid]
    head = txt[:150].replace('\n', ' ')
    print(f"  post-{pid} | {cap} | {len(txt)} симв | {head}")
PY
echo
echo "══════════ сравнение с прежним снимком ══════════"
echo "старый profile.html: $(grep -ac 'data-lb-id=\"profile-post-' /home/kali/cases/forensics_just_open_doc/dd/profile.html) вхождений маркера поста"
grep -aoE 'data-lb-id="profile-post-[0-9]+"' /home/kali/cases/forensics_just_open_doc/dd/profile.html | sort -u
