#!/bin/sh
cd /home/advait/pcb-sandbox
for w in 0 1 2; do
  timeout 1500 /usr/bin/python3 scripts/e419_whole.py $w > runs/builder/e419/whole_w$w.log 2>&1
  tail -n 4 runs/builder/e419/whole_w$w.log | cut -c1-900
done
