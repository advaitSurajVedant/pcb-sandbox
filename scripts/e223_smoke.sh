#!/bin/sh
cd /home/advait/pcb-sandbox
D=runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0
/usr/bin/python3 router/bundle_after.py $D/routed.kicad_pcb runs/builder/e209/rib/input.kicad_pcb runs/builder/e209/pcbench__karabas-nano_karabas-nano-revB/plan.json runs/builder/e223/smoke --n 3 --fr-s 60 "$@" > runs/builder/e223/run2.log 2>&1
grep '^{' runs/builder/e223/run2.log | cut -c1-700
