#!/bin/bash
# usage: scripts/e121_ver_dry.sh small|big budget  -> runs router.bus_vias on a stripped input, prints open count
cd /home/advait/pcb-sandbox
W=runs/builder/e121/vers/$1
mkdir -p $W
if [ $1 = small ]; then
  S=runs/eval/fr-keepout@v40-e11-r1/dev-v2-rs2/pcbench__NiMH-Charger_NiMH_Charger/s0
else
  S=runs/builder/e077/e121run/kitspace_120-channel-test-board/arm0
fi
for e in kicad_pcb kicad_pro kicad_dru; do cp $S/input.$e $W/; done
start=$(date +%s)
/usr/bin/python3 -m router.bus_vias $W/input.kicad_pcb $W/out.kicad_pcb $2 0 > $W/run.log 2>&1
echo "rc=$? secs=$(( $(date +%s) - start ))"
grep BUNDLE_CORE_SUMMARY $W/run.log
python3 tools/autopsy.py partial $W/out.kicad_pcb --input $W/input.kicad_pcb | tail -c 300
