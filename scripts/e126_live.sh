#!/bin/bash
# E126 live: 3 boards x (plain, learned) in parallel, 400 s finisher budget each
cd /home/advait/pcb-sandbox
mkdir -p runs/builder/e126
for b in PSLab karabas-nano 120ch; do
  for a in plain learned; do
    uv run python scripts/e126_live.py run $b $a 400 > runs/builder/e126/${b}_${a}.log 2>&1 &
  done
done
wait
uv run python scripts/e126_live.py sum > runs/builder/e126/sum.log 2>&1
echo done > runs/builder/e126/DONE
