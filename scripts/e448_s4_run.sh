#!/bin/sh
# usage: e448_s4_run.sh <board>  (flag off, then on)
cd /home/advait/pcb-sandbox
for f in 0 1; do
  PCB_E448=$f /usr/bin/python3 scripts/e448_s4.py "$1" 2>&1 | tail -3
done
