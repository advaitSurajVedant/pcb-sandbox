#!/bin/bash
cd /home/advait/pcb-sandbox
for i in 0 1 2; do
  /usr/bin/python3 scripts/e414_lift.py $i 2>&1 | grep -E "^(ctl|GND|VCC|CHUK|RESET|control)"
done
