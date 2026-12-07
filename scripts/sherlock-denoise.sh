#!/bin/bash
# Сколько находок sherlock остаётся после вычитания «универсального шума» —
# площадок, которые sherlock сообщил для всех четырёх ников сразу.
set -u
cd /home/kali/osint-team || exit 1

comm -12 /tmp/yuppii.sites /tmp/r6349880.sites |
  comm -12 - /tmp/Igkart.sites |
  comm -12 - /tmp/infibiss.sites > /tmp/common_noise

echo "площадок в шуме (общих для всех ников): $(wc -l < /tmp/common_noise)"
echo

for f in yuppii r6349880 Igkart infibiss; do
  total=$(wc -l < "/tmp/$f.sites")
  clean=$(comm -23 "/tmp/$f.sites" /tmp/common_noise | wc -l)
  echo "### $f: всего $total, вне шума $clean"
  comm -23 "/tmp/$f.sites" /tmp/common_noise | tr '\n' ','
  echo
  echo
done
