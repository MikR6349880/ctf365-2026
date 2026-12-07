#!/bin/bash
B=http://89.108.127.99:8097
for u in resolver-2026-10.log clearing-dtd.diff route-review.txt; do
  sleep 0.3
  curl -s -m 10 "$B/api/documents/compatibility/$u" -o "/tmp/mr/$u" -w "$u -> %{http_code} %{size_download}\n"
done
echo DONE
