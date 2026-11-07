#!/bin/sh
cd /home/advait/pcb-sandbox
for a in "0 rev" "1" "1 rev" "2" "2 rev"; do
  timeout 280 /usr/bin/python3 scripts/e409_ownlay.py $a 2>&1 | tail -1 | cut -c1-700
done
