#!/bin/sh
# E285 s2 dry run: label 3 boards in parallel, foreground.
cd /home/advait/pcb-sandbox
mkdir -p runs/builder/e285
for n in SensebenderMicro2_SensebenderMicro2 icehat_icehat kitspace_Minisumo_V2.1; do
  timeout 580 uv run python scripts/e285_label.py "$n" --force > "runs/builder/e285/dry_$n.out" 2>&1 &
done
wait
tail -n 3 runs/builder/e285/dry_*.out
