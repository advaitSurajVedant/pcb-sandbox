import sys, json, glob, shutil, re
from pathlib import Path
from collections import Counter
sys.path.insert(0, '.')
from eval import drc, kicad_py, metrics, sexpr, geom
from router.fr_keepout import legalize
R = 'runs/eval/fr-keepout@v67-e14-c1/dev-v2-rs2/'
name = sys.argv[1]
s0 = Path(glob.glob(R + 'pcbench__%s_*/s0' % name)[0]); w = s0 / 'fr-work'
O = Path('runs/builder/e506'); O.mkdir(exist_ok=True)
out = O / (name + '_pre.kicad_pcb')
res = kicad_py.run('import-ses', w / 'board.kicad_pcb', w / 'board.ses', out)
for ext in ('.kicad_pro', '.kicad_dru'):
    if (w / ('input' + ext)).exists(): shutil.copyfile(w / ('input' + ext), O / (name + '_pre' + ext))
inp = w / 'input.kicad_pcb'
base = legalize._uuids(sexpr.parse_file(inp))
r = drc.run(out, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
routed = legalize._uuids(sexpr.parse_file(out)) - base
rows = []
for v in r['report']['violations']:
    if v.get('type') not in legalize.CONFLICT_TYPES or drc._is_excluded(v): continue
    its = v.get('items') or []
    rt = [i for i in its if i.get('uuid') in routed]
    rows.append(dict(type=v['type'], desc=v.get('description'), kinds=[(i.get('description') or '')[:40] for i in its], nrouted=len(rt)))
json.dump(rows, open(O / (name + '_viol.json'), 'w'))
print(name, 'errors', r['errors'], 'viol', len(rows), Counter(x['type'] for x in rows).most_common(5), 'routed items in viol', Counter(x['nrouted'] for x in rows))
