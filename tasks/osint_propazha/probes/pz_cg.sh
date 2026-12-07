#!/bin/bash
set -u
U=6ad607e3-1e30-83eb-8f3e-12611f43866d
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
for url in "https://chatgpt.com/share/$U" "https://chat.openai.com/share/$U" "https://chatgpt.com/c/$U"; do
  printf '%-50s -> ' "$url"
  curl -sSL -m 25 -A "$UA" -H 'Accept: text/html,application/xhtml+xml' -o /tmp/cg.html -w '%{http_code} %{size_download}\n' "$url"
  grep -aoE 'CTF365\{[^}]{0,120}\}' /tmp/cg.html | head -3
  head -c 200 /tmp/cg.html | tr -d '\n'; echo; echo
  sleep 1
done
echo "════ Wayback: есть ли снимок профиля/(UUID) ════"
curl -sS -m 25 "https://archive.org/wayback/available?url=codeby.net/members/tstststststs.310454/" | head -c 400; echo
curl -sS -m 25 "https://archive.org/wayback/available?url=chatgpt.com/share/$U" | head -c 400; echo
