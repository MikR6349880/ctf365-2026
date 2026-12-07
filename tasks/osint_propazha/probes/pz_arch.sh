#!/bin/bash
U=6ad607e3-1e30-83eb-8f3e-12611f43866d
P='https://codeby.net/members/tstststststs.310454/'
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

echo '== CDX: все снимки профиля (prefix) =='
curl -sS -m 40 "http://web.archive.org/cdx/search/cdx?url=codeby.net/members/tstststststs.310454/&matchType=prefix&fl=timestamp,original,statuscode&collapse=urlkey" | head -40
sleep 0.4
echo '== CDX: share chatgpt =='
curl -sS -m 40 "http://web.archive.org/cdx/search/cdx?url=chatgpt.com/share/$U&matchType=prefix&fl=timestamp,original,statuscode" | head -20
sleep 0.4
echo '== CDX: chat.openai.com share =='
curl -sS -m 40 "http://web.archive.org/cdx/search/cdx?url=chat.openai.com/share/$U&matchType=prefix&fl=timestamp,original,statuscode" | head -20
sleep 0.4
echo '== archive.today: newest профиля =='
curl -sS -m 40 -A "$UA" -o /tmp/at.html -w '%{http_code} %{size_download} %{url_effective}\n' -L "https://archive.ph/newest/$P"
grep -aoE 'CTF365\{[^}]{0,120}\}' /tmp/at.html | sort -u | head -5
sleep 0.4
echo '== archive.today: newest share =='
curl -sS -m 40 -A "$UA" -o /tmp/at2.html -w '%{http_code} %{size_download} %{url_effective}\n' -L "https://archive.ph/newest/https://chatgpt.com/share/$U"
grep -aoE 'CTF365\{[^}]{0,120}\}' /tmp/at2.html | sort -u | head -5
sleep 0.4
echo '== memento: share =='
curl -sS -m 40 "http://timetravel.mementoweb.org/api/json/2026/https://chatgpt.com/share/$U" | head -c 800
echo
echo '== memento: profile =='
curl -sS -m 40 "http://timetravel.mementoweb.org/api/json/2026/$P" | head -c 800
echo
echo DONE
