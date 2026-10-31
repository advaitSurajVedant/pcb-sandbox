#!/bin/sh
cd /home/advait/pcb-sandbox
for t in off on; do
  uv run python scripts/e279_run2.py karabas $t 400 > runs/builder/e279/d/k_$t.out 2>&1 &
done
wait
