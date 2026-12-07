#!/bin/bash
PORT=1337

docker run -d \
  --name atm_problem \
  --restart unless-stopped \
  -p ${PORT}:${PORT} \
  --read-only \
  --cap-drop=ALL \
  --security-opt=no-new-privileges:true \
  --memory=128m \
  --cpus=0.5 \
  --pids-limit=50 \
  atm_problem
