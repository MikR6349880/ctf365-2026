#!/bin/bash
# Проверка никнеймов по открытым API площадок: без ключей, без парсинга
# заблокированных антиботом страниц, ответ проверяемый (код/поле).
#
# Отличие от sherlock: здесь мы спрашиваем саму площадку, а не угадываем по коду
# ответа страницы. Отличие от поисковиков: нет слежки по ФИО — только строка ника.
set -u

OUT=/home/kali/osint-team/api-hits.txt
: > "$OUT"

# площадка: URL-шаблон ({u} = ник)
CHECKS="
Reddit|https://www.reddit.com/user/{u}/about.json
GitLab|https://gitlab.com/api/v4/users?username={u}
Keybase|https://keybase.io/_/api/1.0/user/lookup.json?usernames={u}
PyPI|https://pypi.org/user/{u}/
npm|https://www.npmjs.com/~{u}
Kaggle|https://www.kaggle.com/{u}
AtCoder|https://atcoder.jp/users/{u}
CodeChef|https://www.codechef.com/users/{u}
HackerRank|https://www.hackerrank.com/{u}
Twitch|https://www.twitch.tv/{u}
Telegram|https://t.me/{u}
SoundCloud|https://soundcloud.com/{u}
Mastodon|https://mastodon.social/api/v2/search?q={u}&type=accounts
GitHubGists|https://api.github.com/users/{u}/gists
Medium|https://medium.com/@{u}
Steam_search|https://steamcommunity.com/id/{u}
"

for n in yuppii r6349880 Igkart infibiss; do
  echo "##### Ник: $n" | tee -a "$OUT"
  while IFS='|' read -r name url; do
    [ -z "$name" ] && continue
    u="${url//\{u\}/$n}"
    body=$(curl -s -m 20 -L -A 'Mozilla/5.0' -w '\n%{http_code}' "$u" 2>/dev/null)
    code=$(printf '%s' "$body" | tail -n1)
    payload=$(printf '%s' "$body" | head -n -1)

    verdict="-"
    case "$name" in
      Reddit)      verdict=$(printf '%s' "$payload" | jq -r 'if .data and .data.created_utc then "ЕСТЬ, создан " + (.data.created_utc | todate) else "нет" end' 2>/dev/null) ;;
      GitLab)      verdict=$(printf '%s' "$payload" | jq -r 'if type=="array" and length>0 then "ЕСТЬ: " + .[0].username + " (id " + (. [0].id|tostring) + ")" else "нет" end' 2>/dev/null) ;;
      Keybase)     verdict=$(printf '%s' "$payload" | jq -r 'if (.status.code // 0)==0 and (.users|length) > 0 then "ЕСТЬ" else "нет" end' 2>/dev/null) ;;
      Mastodon)    verdict=$(printf '%s' "$payload" | jq -r 'if (.accounts|length) > 0 then "ЕСТЬ: " + ([.accounts[].acct]|join(",")) else "нет" end' 2>/dev/null) ;;
      GitHubGists) verdict=$(printf '%s' "$payload" | jq -r 'if type=="array" then (length|tostring) + " gist(ов)" else "нет" end' 2>/dev/null) ;;
      *)           if [ "$code" = "200" ]; then
                     if printf '%s' "$payload" | grep -qiE 'not found|404|page does not exist|user .* not found|is available'; then
                       verdict="200, но маркеры отсутствия"
                     else
                       verdict="200 (требует ручной сверки)"
                     fi
                   else
                     verdict="HTTP $code"
                   fi ;;
    esac

    printf '  %-14s %s\n' "$name" "${verdict:-сбой}" | tee -a "$OUT"
    sleep 1
  done <<< "$CHECKS"
  echo | tee -a "$OUT"
done

echo "готово: $(date -Is)" | tee -a "$OUT"
