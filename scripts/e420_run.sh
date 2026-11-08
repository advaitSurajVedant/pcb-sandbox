#!/bin/sh
cd /home/advait/pcb-sandbox
mkdir -p runs/builder/e420
for b in nunchuk poncho pslab; do
  timeout 2400 uv run python scripts/e420_ladder.py $b > runs/builder/e420/$b.log 2>&1
done
