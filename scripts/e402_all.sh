#!/bin/sh
# E402 s1: 3 identity runs per board; start count is read from the first lines of fr.log (30 s cap per run)
cd /home/advait/pcb-sandbox
for b in Nunchuk PSLab karabas-nano Aleste; do for k in 1 2 3; do
  timeout 200 /usr/bin/python3 scripts/e402_ident.py $b $k 2>/dev/null | tail -1 >> runs/builder/e402/res.jsonl
done; done
