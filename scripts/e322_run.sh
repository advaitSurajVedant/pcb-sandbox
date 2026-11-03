#!/bin/bash
# E322 s1: negotiated-congestion trunk lay on Aleste. env NPASS (default 30), LAYERS (default B.Cu,F.Cu)
cd /home/advait/pcb-sandbox
export LAYERS=${LAYERS:-B.Cu}
export PF0=${PF0:-0.6} PFG=${PFG:-1.5}
O=runs/builder/e322${TAG}
mkdir -p $O
/usr/bin/python3 -m router.fr_keepout.chain_trunk runs/builder/e318/L/input.kicad_pcb $O/lanes_only.kicad_pcb $O/summary.json 0.0635 > $O/run.out 2> $O/run.err
tools/kicad-cli pcb drc --format json --severity-all --all-track-errors -o $O/drc.json $O/lanes_only.kicad_pcb > /dev/null 2>&1
cp runs/builder/e321/drc_base.json $O/drc_base.json
/usr/bin/python3 - <<'EOF' > $O/drc_sum.txt
import json,collections
a=collections.Counter(v['type'] for v in json.load(open('runs/builder/e322/drc.json'))['violations'])
b=collections.Counter(v['type'] for v in json.load(open('runs/builder/e322/drc_base.json'))['violations'])
print(json.dumps({k:a[k]-b[k] for k in a if a[k]!=b[k]}))
EOF
echo done >> $O/run.out
