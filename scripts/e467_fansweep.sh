#!/bin/sh
cd /home/advait/pcb-sandbox
python3 scripts/e467_mkfan.py
for h in 2.5 4 6; do
  for st in 0.8 1.2; do
    echo "H$h S$st"
    /usr/bin/python3 scripts/e467_fan.py $h 1.2 0.8 $st 2>&1 | grep -v -e assert -e Warn -e Zone | tail -8
  done
done
