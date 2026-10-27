import json, sys
from pathlib import Path
sys.path.insert(0, '.')
import importlib.util
sp = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py')
A = importlib.util.module_from_spec(sp)
sys.modules['autopsy'] = A
sp.loader.exec_module(A)
from router.fr_keepout.e161 import rules_board

R = Path('runs/e143')
out = {}
lists = {}
for b in ['kitspace_PSLab', 'kitspace_120-channel-test-board']:
    d = R / 'e161b-e161' / ('pcbench__' + b)
    v = R / 'e161b-v40x2' / ('pcbench__' + b)
    rb = rules_board(d / 'input.kicad_pcb', d / 'routed.kicad_pcb')
    for k, f in (('plan', d), ('v40x2', v)):
        if b == 'kitspace_PSLab' and k == 'v40x2':
            continue
        a = A.autopsy(f / 'routed.kicad_pcb', d / 'input.kicad_pcb', rules_path=rb)
        out[b + ':' + k] = {'opens': a['opens'], 'classes': a['classes'], 'vias': a['vias']}
        lists[b + ':' + k] = a['list']
        print(b[:12], k, a['opens'], a['classes'], flush=True)


def key(o):
    return (o['net'], tuple(o['a']), tuple(o['b']))


# 120-channel: opens on plan, routed on v40x2 (same net, endpoints not an open there, within 0.5 mm)
P = lists['kitspace_120-channel-test-board:plan']
V = lists['kitspace_120-channel-test-board:v40x2']
vn = {}
for o in V:
    vn.setdefault(o['net'], []).append(o)


def near(o, p):
    return any(abs(o2['a'][0] - o['a'][0]) < .5 and abs(o2['a'][1] - o['a'][1]) < .5 and abs(o2['b'][0] - o['b'][0]) < .5
               and abs(o2['b'][1] - o['b'][1]) < .5 for o2 in vn.get(o['net'], []))


solved = [o for o in P if not near(o, V)]
cnt = {}
for o in solved:
    cnt[o['class']] = cnt.get(o['class'], 0) + 1
out['120ch_plan_open_v40x2_routed'] = {'n': len(solved), 'of': len(P), 'classes': cnt}
print(out['120ch_plan_open_v40x2_routed'])
json.dump(out, open('runs/builder/e173/autopsy.json', 'w'), indent=1)
