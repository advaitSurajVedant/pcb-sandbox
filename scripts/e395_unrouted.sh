#!/bin/sh
cd /home/advait/pcb-sandbox/runs/builder/e391s2/ident/work
for d in */w*; do
  echo "== $d"
  grep -o "started with [0-9]* unrouted nets" $d/fr.log | head -1
  sed -n '/could not be routed/,/Auto-routing stage completed/p' $d/fr.log | grep -E "^ +- " | head -10
done 2>&1 | cut -c1-170
