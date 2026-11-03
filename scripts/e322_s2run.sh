#!/bin/bash
# E322 s2: usage e322_s2run.sh <tag> ; env PERWIRE LAYERS NPASS PF0 PFG
cd /home/advait/pcb-sandbox
O=runs/builder/e322_$1; mkdir -p $O
/usr/bin/python3 -m router.fr_keepout.chain_trunk runs/builder/e318/L/input.kicad_pcb $O/lanes_only.kicad_pcb $O/summary.json 0.0635 > $O/run.out 2> $O/run.err
tools/kicad-cli pcb drc --format json --severity-all --all-track-errors -o $O/drc.json $O/lanes_only.kicad_pcb > /dev/null 2>&1
/usr/bin/python3 scripts/e322_drcsum.py $O > $O/drc_sum.txt
echo done >> $O/run.out
