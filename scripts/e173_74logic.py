import json, re, sys, math, statistics as st
from pathlib import Path
sys.path.insert(0, '.')
import importlib.util
sp = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py')
A = importlib.util.module_from_spec(sp)
sys.modules['autopsy'] = A
sp.loader.exec_module(A)
d = Path('runs/e143/e161/pcbench__74Logic_SA_ADC_SA-ADC')
rep = json.load(open('runs/builder/e173/74logic_report.json'))
pl = A.parse_board(d / 'e161-plan/e136-work/plan.kicad_pcb')
inp = A.parse_board(d / 'input.kicad_pcb')
fin = A.parse_board(d / 'routed.kicad_pcb')


def segs(b):
    return [(t[0], t[1], t[2], t[3], b['nets'][t[6]]) for t in b['tracks']]


print('tracks in/plan/final', len(inp['tracks']), len(pl['tracks']), len(fin['tracks']),
      'vias', len(inp['vias']), len(pl['vias']), len(fin['vias']))
S = segs(pl)
Sin = segs(inp)


def dist(p, s):
    x, y = p
    x1, y1, x2, y2, _ = s
    dx, dy = x2 - x1, y2 - y1
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / L))
    return math.hypot(x - (x1 + t * dx), y - (y1 + t * dy))


def owner(item):
    m = re.match(r'(Track|Via) \[([^\]]*)\]', item['description'])
    if not m:
        return 'pad/other'
    net = m.group(2)
    p = (item['pos']['x'], item['pos']['y'])
    if m.group(1) == 'Via':
        return 'plan' if any(abs(v[0] - p[0]) < 0.02 and abs(v[1] - p[1]) < 0.02 for v in pl['vias']) else 'fr'
    if any(s[4] == net and dist(p, s) < 0.06 for s in Sin):
        return 'input'
    return 'plan' if any(s[4] == net and dist(p, s) < 0.06 for s in S) else 'fr'


res = {}
short = {}
for v in rep['violations']:
    t = v['type']
    if t not in ('clearance', 'track_width'):
        continue
    own = [owner(i) for i in v['items']]
    if 'fr' in own and 'plan' in own:
        key = 'mixed'
    elif 'fr' in own:
        key = 'fr_only'
    elif 'plan' in own:
        key = 'plan_only'
    else:
        key = 'neither'
    res.setdefault(t, {}).setdefault(key, 0)
    res[t][key] += 1
    m = re.search(r'([0-9.]+) mm; actual ([0-9.]+) mm', v['description'])
    if not m:
        m = re.search(r'min width ([0-9.]+) mm; actual ([0-9.]+) mm', v['description'])
    if m:
        short.setdefault(t, {}).setdefault(key, []).append(round((float(m.group(1)) - float(m.group(2))) * 1000))
out = {'counts': res,
       'shortfall_um': {t: {k: [min(x), int(st.median(x)), max(x)] for k, x in dd.items()} for t, dd in short.items()}}
json.dump(out, open('runs/builder/e173/74logic.json', 'w'), indent=1)
print(json.dumps(out))
