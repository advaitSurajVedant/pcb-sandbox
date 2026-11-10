import json, sys, re
from pathlib import Path
sys.path.insert(0, '.')
from eval import drc
root = Path('runs/builder/e482')
arms = ['PLAINa', 'PLAINb', 'SHORT', 'ANGLE']
boards = ['PSLab', 'Aleste', '120ch', 'ExG', 'nunchuk']
out = {}
for b in boards:
    for a in arms:
        d = root / a / b
        ap = json.loads(re.split(r'\n\}\n', (d/'autopsy.json').read_text())[0] + '\n}')
        try:
            r = drc.run(d/'routed.kicad_pcb')
            sh, er = r['shorts'], r['errors']
        except Exception as e:
            sh, er = -1, str(e)[:40]
        out[f'{a}/{b}'] = dict(opens=ap['opens'], wires=ap['classes']['wires'], via_c=ap['classes']['via'],
                               free=ap['classes']['free'], walled=ap['classes']['walled'],
                               vias=ap['vias'].get('ours'), shorts=sh, drc=er)
json.dump(out, open(root/'table.json', 'w'), indent=1)
for b in boards:
    print(b, ' | '.join(f"{a}: o{out[f'{a}/{b}']['opens']} w{out[f'{a}/{b}']['wires']} s{out[f'{a}/{b}']['shorts']} d{out[f'{a}/{b}']['drc']} v{out[f'{a}/{b}']['vias']}" for a in arms))
