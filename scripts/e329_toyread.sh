#!/bin/bash
cd /home/advait/pcb-sandbox/runs/builder/e329/toy
for t in normal shove_fix fix; do
  echo "== $t"
  grep -iE "unrouted|shove|unknown|error|warn" $t.log | head -4
  grep -E "\(net |\(path|\(via" $t.ses | tr -s ' ' | head -12
done
