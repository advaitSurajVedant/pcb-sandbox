#!/bin/sh
cd /home/advait/pcb-sandbox
for i in 0 1 2; do /usr/bin/python3 scripts/e406_merge.py $i 2>&1 | tail -4; done
