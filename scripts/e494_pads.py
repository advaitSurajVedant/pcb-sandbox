import json, collections, pcbnew
R = 'runs/builder/e492/'
plan = json.load(open(R + 'plans/O/1efb10c525127ea8.json'))['segments']
b = pcbnew.LoadBoard(R + 'O/fr-work/input.kicad_pcb')
F = b.GetLayerID('F.Cu')
pads = [p for p in b.GetPads() if p.IsOnLayer(F)]
out = collections.Counter()
tot = collections.Counter()
for s in plan:
    n = s['net']
    tot[n] += 1
    mid = [(s['a'][0] + s['b'][0]) / 2, (s['a'][1] + s['b'][1]) / 2]
    cl = int((s['w'] / 2 + 0.2) * 1e6)
    for pt in (s['a'], s['b'], mid):
        v = pcbnew.VECTOR2I(int(pt[0] * 1e6), int(pt[1] * 1e6))
        if any(p.GetNetname() != n and p.HitTest(v, cl) for p in pads):
            out[n] += 1
            break
kk = {n: (out[n], tot[n]) for n in tot if 'KK' in n}
print('KK pieces hitting other-net pad clearance', kk)
print('all nets: pieces with pad clash', sum(out.values()), 'of', sum(tot.values()))
