#!/bin/bash
B=http://89.108.127.99:15248
for P in /operator /operator/queue /operator/reviews /admin /reviews /observations /api/observations /api/reviews /queue /status /api/status /internal /desk /review /moderation /api/queue /api/evidence /evidence/list; do
  sleep 0.25
  printf 'GET %s -> %s | %s\n' "$P" "$(curl -s -m 8 -o /tmp/ast/o -w '%{http_code}' "$B$P")" "$(head -c 90 /tmp/ast/o)"
done
echo '== POST /submit с evidence_url на артефакт =='
sleep 0.4
curl -s -m 15 -D /tmp/ast/h_sub -o /tmp/ast/sub.html -w '%{http_code} %{size_download} redirect=%{redirect_url}\n' -X POST "$B/submit" --data-urlencode 'bank=TestBank' --data-urlencode 'subject=probe-0612' --data-urlencode 'note=probe note' --data-urlencode 'evidence_url=/evidence/EV-abbaf757552f66c8'
head -6 /tmp/ast/h_sub
grep -aoE '(href|action)="[^"]{1,120}"|/submit/[a-zA-Z0-9_-]+|/observations/[a-zA-Z0-9_-]+|OB-[a-zA-Z0-9_-]+' /tmp/ast/sub.html | sort -u | head -12
grep -aoE '.{40}(оператор|очеред|просмотр|отдых|перерыв|минут).{120}' /tmp/ast/sub.html | head -8
echo DONE
