#!/bin/sh
cd /home/advait/pcb-sandbox
for i in 0 1 2; do
  /usr/bin/python3 scripts/e406_run.py Nunchuk $i 300 2>&1 | tail -3
done
