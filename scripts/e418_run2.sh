#!/bin/sh
cd /home/advait/pcb-sandbox
for w in 0 1 2; do /usr/bin/python3 scripts/e418_lift2.py $w > runs/builder/e418/l2_w$w.log 2>&1; done
