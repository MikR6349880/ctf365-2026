#!/bin/bash
B=http://89.108.127.99:8099
curl -s -m 10 "$B/portal.js" -o /tmp/qz_portal.js
wc -c /tmp/qz_portal.js
echo '== пути в js =='
grep -aoE '"/[a-zA-Z0-9_/.-]+"|'"'"'/[a-zA-Z0-9_/.-]+'"'"'' /tmp/qz_portal.js | sort -u | head -40
echo '== слова =='
grep -aoiE 'queue|artifact|snapshot|dispatch|poll|event|continue|terminal' /tmp/qz_portal.js | sort | uniq -c
echo '== фрагменты про artifact/queue =='
grep -aoE '.{80}(artifact|queue|dispatch).{120}' /tmp/qz_portal.js | head -20
echo DONE
