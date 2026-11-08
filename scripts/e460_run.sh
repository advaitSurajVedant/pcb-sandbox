#!/bin/bash
# E460: offline lay on Aleste with the reason log -> runs/builder/e460/lay.json
cd /home/advait/pcb-sandbox
export E318_SHORT=1 E375_SSHAPE=1 E359_LAYCAP=400 E460_LOG=1 E340_LOG=1
O=runs/builder/e460; mkdir -p $O
S=runs/builder/e375/full/aleste
for e in kicad_pcb kicad_pro kicad_dru; do cp $S/input.$e $O/input.$e; done
timeout 900 /usr/bin/python3 -m router.fr_keepout.lane_ribbon_lay $O/input.kicad_pcb $O/lay.kicad_pcb > $O/lay.json 2> $O/lay.err
echo "exit $?" > $O/done.txt
