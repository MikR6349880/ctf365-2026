#!/bin/bash
B=http://89.108.127.99:15248
for P in /admin/queue /admin/incidents /admin/reviews /admin/evidence /admin/publish /admin/flag /admin/settings /admin/logout /admin/api/incidents /admin/api/queue /admin/export /admin/observations /admin/notes /admin/health; do
  sleep 0.25
  printf '%s -> %s\n' "$P" "$(curl -s -m 8 -o /tmp/ast/a2 -w '%{http_code} redirect=%{redirect_url}' "$B$P")"
done
echo DONE
