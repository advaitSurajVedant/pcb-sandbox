#!/bin/bash
cd /home/advait/pcb-sandbox
for v in 71 72; do
d="runs/eval/fr-keepout@v$v-e14-t1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0"
uv run python tools/autopsy.py board "$d/routed.kicad_pcb" --input "$d/input.kicad_pcb" --json runs/builder/e561/j$v.json >/dev/null
done
python3 -c "
import json;d=json.load(open('runs/builder/e561/j72.json'));print(list(d))
for k,v in d.items():
    if isinstance(v,list) and v: print(k,json.dumps(v[0])[:500])"
