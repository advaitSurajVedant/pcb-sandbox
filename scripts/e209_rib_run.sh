#!/bin/sh
# fast loop: ribbons on karabas-nano from the saved plan; prints summary + per-bundle laid/fail
D=${1:-runs/builder/e209/pcbench__karabas-nano_karabas-nano-revB}
IN=${2:-runs/builder/e209/rib/input.kicad_pcb}
O=runs/builder/e209/fast
mkdir -p $O
/usr/bin/python3 router/core/ribbons.py $IN $D/plan.json $O/out.kicad_pcb $O/rep.json 2>&1 | tail -5
/usr/bin/python3 - <<'E'
import json
r=json.load(open('runs/builder/e209/fast/rep.json'))
print(' '.join('%d/%d%s'%(b['laid'],b['wires'],'A' if b.get('astar') else '') for b in r['bundles']))
E
