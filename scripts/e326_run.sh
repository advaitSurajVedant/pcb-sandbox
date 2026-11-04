#!/bin/bash
# E326: usage e326_run.sh <short> <dev-v2 board dir> <phase: lay|trunk|drc>; one board, nice, offline.
cd /home/advait/pcb-sandbox
N=$1; S=runs/structure-freeze/dev-v2-rs2/$2; O=runs/builder/e326/$N
mkdir -p $O
case $3 in
lay)
  for e in kicad_pcb kicad_pro kicad_dru; do cp $S/input.$e $O/input.$e 2>/dev/null; done
  s=$(date +%s)
  E318_SHORT=1 nice -n 10 timeout 570 /usr/bin/python3 -m router.fr_keepout.lane_ribbon_lay $O/input.kicad_pcb $O/lay.kicad_pcb > $O/lay.json 2> $O/lay.err
  echo "lay exit $? s $(( $(date +%s) - s ))" > $O/time.txt
  cp $O/lay.json $O/lanes.json ;;
trunk)
  s=$(date +%s)
  LANES=$O/lanes.json PERWIRE=1 LAYERS=B.Cu,F.Cu nice -n 10 timeout ${TMO:-570} /usr/bin/python3 -m router.fr_keepout.chain_trunk $O/input.kicad_pcb $O/lanes_only.kicad_pcb $O/summary.json 0.0635 > $O/run.out 2> $O/run.err
  echo "trunk exit $? s $(( $(date +%s) - s ))" >> $O/time.txt ;;
drc)
  tools/kicad-cli pcb drc --format json --severity-all --all-track-errors -o $O/drc_base.json $O/input.kicad_pcb > /dev/null 2>&1
  tools/kicad-cli pcb drc --format json --severity-all --all-track-errors -o $O/drc.json $O/lanes_only.kicad_pcb > /dev/null 2>&1
  /usr/bin/python3 scripts/e326_drcsum.py $O > $O/drc_sum.txt ;;
esac
