#!/bin/bash
# usage: e127_run.sh <first|best> <budget_s>; three boards in parallel
cd /home/advait/pcb-sandbox
for b in PSLab karabas-nano P8000; do
  python3 scripts/e127_finish.py $b $2 $1 > runs/builder/e127_$1_$b.log 2>&1 &
done
wait
