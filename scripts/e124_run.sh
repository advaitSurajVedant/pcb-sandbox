#!/bin/bash
# E124: usage e124_run.sh [w]  -- bundle arm (tag e124b) or, with "w", the one-wire arm (tag e124w)
cd /home/advait/pcb-sandbox
export BUNDLE_SMOOTH_VIAS=1 BUNDLE_DUMP_REJECTS=1 BUNDLE_SHIFT_VIAS=1 BUNDLE_SHIFT_OWNVIA=1
T=e124b
if [ "$1" = w ]; then export BUNDLE_ONE_WIRE=1; T=e124w; fi
bash scripts/e101_run3.sh $T 1 1 1
for b in PSLab karabas-nano P8000; do tail -1 runs/builder/e101_${T}_$b.log | cut -c1-400; done
