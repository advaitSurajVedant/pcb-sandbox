#!/bin/bash
# sweep E467 dry fit settings: HOP PF WP
cd /home/advait/pcb-sandbox
for a in "2.5 1.2 0.6" "6 1.2 0.6" "8 1.2 0.6" "8 2.0 0.6" "12 1.5 0.6"; do
  echo "== $a"
  /usr/bin/python3 scripts/e467_fit.py $a | grep -E "via-hop|stub-th|same-layer|hits" | tr '\n' ' '
  echo
done
