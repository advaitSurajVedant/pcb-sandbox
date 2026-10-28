import sys,json
sys.path.insert(0,'.')
from pathlib import Path
from router.fr_keepout import last_pass, fallback
d=Path('runs/builder/e192/karabas')
_,rep,_=last_pass._score(d/'routed.kicad_pcb', d/'input.kicad_pcb')
for c in fallback.connections_pos(rep)[:12]: print(c[0],c[3],c[4])
a=json.load(open('runs/autopsy/fr-keepout@v40-e14-c1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB.json'))
for o in a['list'][:4]: print(o['net'],o['a'],o['b'])
