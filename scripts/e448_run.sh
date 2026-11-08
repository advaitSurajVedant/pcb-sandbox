#!/bin/sh
cd /home/advait/pcb-sandbox
for flag in 0 1; do
 for b in Aleste karabas-nano; do
  PCB_E448=$flag timeout 500 /usr/bin/python3 scripts/e448_search.py $b nodraw 2>&1 | grep -E "^##|pooled|Error|error"
 done
done
