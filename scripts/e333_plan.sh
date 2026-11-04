#!/bin/bash
# E333 step 1: stub-keeping extract (E333_KEEP_ALL=1) on the three boards' lays; prints segment counts.
cd /home/advait/pcb-sandbox
for B in kitspace_Control_20Board karabas-nano_karabas-nano-revB srambo_1_srambo_1; do
  O=runs/builder/e332/$B
  echo "$B input_segments $(grep -c '(segment' $O/input.kicad_pcb) lay_segments $(grep -c '(segment' $O/lay.kicad_pcb)"
  E333_KEEP_ALL=1 /usr/bin/python3 -m router.fr_keepout.trunk_fix extract $O/lay.kicad_pcb $O/kept_all.json $O/kept_all.kicad_pcb 2>&1 | tail -1
done
