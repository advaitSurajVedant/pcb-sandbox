#!/bin/sh
cd /home/advait/pcb-sandbox
rm -rf runs/builder/e279/c/srambo
for t in off nowires on; do
  uv run python scripts/e279_run.py srambo $t 150 > runs/builder/e279/s2_$t.out 2>&1 &
done
wait
