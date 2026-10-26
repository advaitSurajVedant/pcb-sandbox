#!/bin/bash
# E126: DRC violation counts per board: stored v40 vs plain vs learned finisher outputs
cd /home/advait/pcb-sandbox
B=runs/eval/fr-keepout@v40-e11-r2/dev-v2-rs2
D=runs/builder/e126/drc
mkdir -p $D
declare -A N=([PSLab]=pcbench__kitspace_PSLab [karabas-nano]=pcbench__karabas-nano_karabas-nano-revB [120ch]=pcbench__kitspace_120-channel-test-board)
for s in PSLab karabas-nano 120ch; do
  for a in v40 plain learned; do
    if [ $a = v40 ]; then f=$B/${N[$s]}/s0/routed.kicad_pcb; else f=runs/builder/e126/${s}_$a.kicad_pcb; fi
    cp $B/${N[$s]}/s0/routed.kicad_dru $D/${s}_$a.kicad_dru 2>/dev/null
    cp $B/${N[$s]}/s0/routed.kicad_pro $D/${s}_$a.kicad_pro 2>/dev/null
    cp $f $D/${s}_$a.kicad_pcb
    tools/kicad-cli pcb drc --format json --severity-error -o $D/${s}_$a.json $D/${s}_$a.kicad_pcb > /dev/null 2>&1
    python3 -c "
import json,collections,sys
d=json.load(open('$D/${s}_$a.json'))
c=collections.Counter(v['type'] for v in d.get('violations',[]))
u=len(d.get('unconnected_items',[]))
print('$s','$a',sum(c.values()),dict(c.most_common(4)),'unconn',u)
"
  done
done
