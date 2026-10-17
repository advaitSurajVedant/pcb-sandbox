import json
import sys
from pathlib import Path
sys.path.insert(0, '.')
from router.fr_keepout import reroute
out = {}
for k in ('mppt', 'dropbot'):
    for s in ('off', 'on'):
        d = f'runs/builder/grouping-model/step4/p2/{k}-{s}/'
        out[f'{k}-{s}'] = list(reroute._score(Path(d + 'routed.kicad_pcb'), Path(d + 'input.kicad_pcb'), Path(d + 'fr-work')))
print(json.dumps(out))
