#!/bin/sh
cd /home/advait/pcb-sandbox
mkdir -p runs/builder/e279/d
for t in off on; do
  uv run python scripts/e279_run2.py srambo $t 400 > runs/builder/e279/d/$t.out 2>&1 &
done
wait
