#!/bin/bash
cd /home/advait/pcb-sandbox
export BUNDLE_SMOOTH_VIAS=1 BUNDLE_DUMP_REJECTS=1 BUNDLE_SHIFT_VIAS=1
bash scripts/e101_run3.sh e111 1 1 1
for b in PSLab karabas-nano P8000; do tail -1 runs/builder/e101_e111_$b.log | cut -c1-400; done
