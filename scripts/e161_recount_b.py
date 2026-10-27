import json, sys
from pathlib import Path
sys.path.insert(0, '.')
from router.fr_keepout.e161 import rules_board, score
out = {}
for b in ['kitspace_PSLab', 'kitspace_120-channel-test-board']:
    d = Path('runs/e143/e161b-e161/pcbench__' + b)
    v = Path('runs/e143/e161b-v40x2/pcbench__' + b)
    rb = rules_board(d / 'input.kicad_pcb', d / 'routed.kicad_pcb')
    row = {}
    for k, f in (('kept', d / 'routed.kicad_pcb'), ('v40x2', v / 'routed.kicad_pcb')):
        try:
            row[k] = list(score(f, rb))
        except Exception as e:
            row[k] = 'err ' + str(e)[:80]
    out[b] = row
    print(b, row, flush=True)
json.dump(out, open('runs/builder/e161/recount_b.json', 'w'), indent=1)
