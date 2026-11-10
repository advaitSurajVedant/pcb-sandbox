import json, math, sys, collections
import pcbnew
R = 'runs/builder/e492/'
plan = json.load(open(R + 'plans/O/1efb10c525127ea8.json'))
def L(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
pm = collections.defaultdict(float); pn = collections.defaultdict(int)
for s in plan['segments']:
    if 'KK' in s['net']:
        pm[(s['net'], s['layer'])] += L(s['a'], s['b']); pn[s['net']] += 1
ends = {(round(s['a'][0], 2), round(s['a'][1], 2)) for s in plan['segments'] if 'KK' in s['net']}
ends |= {(round(s['b'][0], 2), round(s['b'][1], 2)) for s in plan['segments'] if 'KK' in s['net']}
out = {'plan': {f'{k[0]}|{k[1]}': round(v, 1) for k, v in pm.items()}, 'plan_n': pn}
for tag, path in [('O_import', R + 'O/stages/01-import.kicad_pcb'), ('O_final', R + 'O/routed.kicad_pcb'),
                  ('P_import', R + 'P/stages/01-import.kicad_pcb'), ('P_final', R + 'P/routed.kicad_pcb')]:
    b = pcbnew.LoadBoard(path)
    mm = collections.defaultdict(float); near = collections.defaultdict(float); cnt = collections.Counter()
    for t in b.GetTracks():
        if t.GetClass() != 'PCB_TRACK':
            continue
        n = t.GetNetname(); ly = b.GetLayerName(t.GetLayer())
        a = (t.GetStart().x/1e6, t.GetStart().y/1e6); c = (t.GetEnd().x/1e6, t.GetEnd().y/1e6)
        l = L(a, c)
        if 'KK' in n:
            mm[f'{n}|{ly}'] += l; cnt[n] += 1
        if (round(a[0], 2), round(a[1], 2)) in ends and (round(c[0], 2), round(c[1], 2)) in ends:
            near[n] += l
    out[tag] = {'mm': {k: round(v, 1) for k, v in mm.items()}, 'n': dict(cnt),
                'at_plan_ends_by_net': {k: round(v, 1) for k, v in near.items() if v > 20}}
json.dump(out, open('runs/builder/e493/count.json', 'w'), indent=1)
for k, v in out.items():
    print(k, json.dumps(v)[:260])
