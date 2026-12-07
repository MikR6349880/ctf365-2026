#!/bin/bash
for i in $(seq 1 20); do
  if timeout 5 bash -c 'echo > /dev/tcp/94.139.251.227/8000' 2>/dev/null; then
    echo "OOB OPEN at attempt $i ($(date -u +%H:%M:%S) UTC)"
    exit 0
  fi
  sleep 30
done
echo 'OOB still closed after 10 min'
exit 1
