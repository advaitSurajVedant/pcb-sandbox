#!/bin/bash
# E375: full lay (+S-shape candidates) and plan extract for Aleste and karabas-nano -> runs/builder/e375/full/<short>
cd /home/advait/pcb-sandbox
export E318_SHORT=1 E375_SSHAPE=1 E359_LAYCAP=${CAP:-400}
R=runs/eval/fr-keepout@v61-e14-c2/dev-v2-rs2
for pair in $@; do
  s=${pair%%:*}; F=${pair#*:}; O=runs/builder/e375/full/$s; mkdir -p $O
  for e in kicad_pcb kicad_pro kicad_dru; do cp $R/$F/s0/input.$e $O/input.$e 2>/dev/null; done
  timeout 900 /usr/bin/python3 -m router.fr_keepout.lane_ribbon_lay $O/input.kicad_pcb $O/lay.kicad_pcb > $O/lay.json 2> $O/lay.err
  echo "$s lay exit $?" >> runs/builder/e375/full/log.txt
  /usr/bin/python3 -m router.fr_keepout.trunk_fix extract $O/lay.kicad_pcb $O/kept.json $O/kept.kicad_pcb > $O/extract.out 2>&1
  echo "$s extract exit $?" >> runs/builder/e375/full/log.txt
done
echo done >> runs/builder/e375/full/log.txt
