#!/bin/bash
cd /home/advait/pcb-sandbox
export LAYERS=B.Cu DUMP=runs/builder/e322/s2_dump.json NPASS=${NPASS:-5}
mkdir -p runs/builder/e322_s2a
/usr/bin/python3 -m router.fr_keepout.chain_trunk runs/builder/e318/L/input.kicad_pcb runs/builder/e322_s2a/lanes_only.kicad_pcb runs/builder/e322_s2a/summary.json 0.0635 > runs/builder/e322_s2a/run.out 2> runs/builder/e322_s2a/run.err
echo done >> runs/builder/e322_s2a/run.out
