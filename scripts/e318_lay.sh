#!/bin/bash
# E318: lay Aleste lanes (short groups direct, ramped via rows) -> runs/builder/e318/lanes_input.kicad_pcb
R=/home/advait/pcb-sandbox
O=$R/runs/builder/e318/L
mkdir -p $O
S=$R/runs/structure-freeze/dev-v2-rs2/pcbench__Aleste-520EX_aleste
for e in kicad_pcb kicad_pro kicad_dru; do cp $S/input.$e $O/input.$e; done
cd $R
export E315_ROWS=$R/runs/builder/e315/viarows.json
export E318_SHORT=1
s=$(date +%s)
timeout 1500 /usr/bin/python3 -m router.fr_keepout.lane_ribbon_lay $O/input.kicad_pcb $R/runs/builder/e318/lanes_input.kicad_pcb > $O/lay.out 2> $O/lay.err
echo "exit $? lay_s $(( $(date +%s) - s ))"
