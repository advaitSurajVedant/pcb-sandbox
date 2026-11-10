#!/usr/bin/env bash
# control: toy without the crossing net
cd /home/advait/pcb-sandbox
D=runs/builder/e495/toy_nw
python3 scripts/e495_toy.py $D nowall
for a in chopped long none; do
  timeout 300 tools/freerouting -de $D/$a.dsn -do $D/$a.ses -mp 8 -mt 1 > $D/$a.log 2>&1
done
python3 scripts/e495_ses.py $D
