#!/bin/sh
cd /home/advait/pcb-sandbox
for w in 0 1 2; do /usr/bin/python3 scripts/e419_lift3.py $w > runs/builder/e419/l_w$w.log 2>&1; done
