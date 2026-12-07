#!/bin/bash
B=http://89.108.127.99:15248
curl -s -m 10 "$B/evidence" -o /tmp/ast/ev_list.html
wc -c /tmp/ast/ev_list.html
grep -aoE 'EV-[a-f0-9]+|RF-[a-f0-9]+' /tmp/ast/ev_list.html | sort -u | head -20
grep -aoE 'href="[^"]{1,90}"' /tmp/ast/ev_list.html | sort -u | head -20
echo DONE
