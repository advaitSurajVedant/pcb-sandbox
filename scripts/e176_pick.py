"""E176 step 4: replay the pick on the 4 saved boards (no Freerouting)."""
import json, sys
from pathlib import Path
sys.path.insert(0, '.'); sys.path.insert(0, 'tools')
from router.fr_keepout.e161 import rules_board, scorer_key
R = Path('runs/e143/e176-e161'); out = {}
for d in sorted(R.glob('pcbench__*')):
    rb = rules_board(d / 'input.kicad_pcb', d / 'routed.kicad_pcb')
    row = {'rules_from': str(rb)}
    for k, f in (('v40', d / 'stages/10-pour.kicad_pcb'), ('plan', d / 'e161-plan/routed.kicad_pcb')):
        if f.exists():
            row[k] = list(scorer_key(d / 'input.kicad_pcb', f, rb))
    row['pick'] = 'plan' if 'plan' in row and ('v40' not in row or tuple(row['plan']) < tuple(row['v40'])) else 'v40'
    out[d.name[9:]] = row; print(d.name[9:30], row, flush=True)
json.dump(out, open('runs/builder/e176/pick.json', 'w'), indent=1)
