#!/bin/bash
# E375: lay only group $1 of Aleste with env set $2 (base|fix|s|fixs)
cd /home/advait/pcb-sandbox
O=runs/builder/e375/p_$1_$2; mkdir -p $O
S=runs/eval/fr-keepout@v61-e14-c2/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0
for e in kicad_pcb kicad_pro kicad_dru; do cp $S/input.$e $O/input.$e 2>/dev/null; done
case $2 in
  s|fixs) export E375_SSHAPE=1;;
esac
case $2 in
  fix|fixs) export E338_EXACT=1 E343_PADFIX=1 E346_PLAN=1;;
esac
E318_SHORT=1 E356_GROUP=$1 E359_LAYCAP=240 timeout 500 /usr/bin/python3 -m router.fr_keepout.lane_ribbon_lay $O/input.kicad_pcb $O/lay.kicad_pcb > $O/lay.json 2> $O/lay.err
echo done $? > $O/done
