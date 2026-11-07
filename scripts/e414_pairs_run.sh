#!/bin/bash
cd /home/advait/pcb-sandbox
for i in 0 1 2; do
  timeout 2400 /usr/bin/python3 scripts/e414_pairs.py $i > runs/builder/e414/s2_w$i.log 2>&1 &
done
wait
