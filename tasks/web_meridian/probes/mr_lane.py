#!/bin/bash
B=http://89.108.127.99:8097
for P in CLR-2610-071-archive.xml archive/CLR-2610-071.xml CLR-2610-071-ARCHIVE.xml ESCROW-AUDIT-71.xml INST-071-A.xml; do
  sleep 2.5
  printf 'GET /api/documents/%s -> %s %s\n' "$P" "$(curl -s -m 10 -o /tmp/mr/d -w '%{http_code}' "$B/api/documents/$P")" "$(head -c 60 /tmp/mr/d)"
done
for H in 'X-Meridian-Lane: ARCHIVE' 'X-Meridian-Lane: archive' 'X-Meridian-Operation: release'; do
  sleep 2.5
  printf 'reconcile [%s] -> %s\n' "$H" "$(curl -s -m 15 -o /tmp/mr/r -w '%{http_code}' -X POST "$B/api/imports/reconcile" -H 'Content-Type: application/xml' -H "$H" --data-binary @/tmp/mr/doc.xml)"
  head -c 200 /tmp/mr/r; echo
done
echo DONE
