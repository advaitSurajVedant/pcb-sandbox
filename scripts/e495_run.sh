#!/usr/bin/env bash
# run Freerouting on the three toy arms
cd /home/advait/pcb-sandbox
D=runs/builder/e495/toy
python3 scripts/e495_toy.py $D
for a in chopped long none; do
  timeout 300 tools/freerouting -de $D/$a.dsn -do $D/$a.ses -mp 8 -mt 1 > $D/$a.log 2>&1
  echo $a $?
done
