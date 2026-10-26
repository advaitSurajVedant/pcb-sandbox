#!/bin/bash
# usage: e132_run.sh <budget_s> <n_random>; three boards in parallel
cd /home/advait/pcb-sandbox
for b in PSLab karabas-nano P8000; do
  python3 scripts/e132_relay.py $b $1 $2 > runs/builder/e132/$b.log 2>&1 &
done
wait
