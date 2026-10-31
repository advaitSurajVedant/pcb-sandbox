#!/bin/bash
cd /home/advait/pcb-sandbox
F=runs/builder/e291/full/srambo/all/fr-work
for s in board p2-0 p2-1 p2-2; do
  echo "== $s"
  python3 scripts/e291_ses_vs_lanes.py $F $s 2>&1 | tail -6 | cut -c1-300
done
grep -c RIBD $F/p2-1.dsn
grep -m3 'protect' $F/p2-1.dsn | cut -c1-200
