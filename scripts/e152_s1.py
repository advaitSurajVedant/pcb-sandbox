import json, subprocess, collections, sys
from pathlib import Path
sys.path.insert(0, '.')
from eval import drc, metrics
A = 'runs/e143/e148/pcbench__kitspace_PSLab/e148_arms/plan15/'
inp = Path(A + 'fr-work/input.kicad_pcb')
import glob
pro = A + 'fr-work/input.kicad_pro'
d = json.load(open(pro))
print('rules', [(c.get('name'), c.get('clearance')) for c in d['net_settings']['classes']],
      d['board']['design_settings']['rules'].get('min_clearance'), glob.glob(A + 'fr-work/*.kicad_dru'))
boards = {
    'premargin_01-import': A + 'stages/01-import.kicad_pcb',
    'premargin_02-legalize': A + 'stages/02-legalize.kicad_pcb',
    'premargin_final': A + 'routed.kicad_pcb',
    'margin_dry_plan': 'runs/builder/e148/d1/e136-work/plan.kicad_pcb',
    'margin_dry_final': 'runs/builder/e148/d1/routed.kicad_pcb',
}
out = {}
Path('runs/builder/e152').mkdir(parents=True, exist_ok=True)
for k, b in boards.items():
    if not Path(b).exists():
        out[k] = 'missing'
        continue
    o = 'runs/builder/e152/%s_plain.json' % k
    subprocess.run(['tools/kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-error', '-o', o, b],
                   capture_output=True)
    pl = collections.Counter(x['type'] for x in json.load(open(o))['violations'])
    r = drc.run(Path(b), rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    ev = collections.Counter(v['type'] for v in r['report'].get('violations') or [] if metrics._is_error(v))
    out[k] = dict(plain_clear=pl.get('clearance', 0), eval_clear=ev.get('clearance', 0), eval_all=dict(ev))
json.dump(out, open('runs/builder/e152/s1_raw.json', 'w'), indent=1)
for k, v in out.items():
    print(k, v if isinstance(v, str) else (v['plain_clear'], v['eval_clear'], v['eval_all']))
