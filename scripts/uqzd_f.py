import json, sys
try:
    import pcbnew
except Exception as e:
    print('nopcbnew', e)
    sys.exit()


def fps(p):
    b = pcbnew.LoadBoard(p)
    o = {}
    for f in b.GetFootprints():
        pos = f.GetPosition()
        o[f.GetReference()] = (round(pos.x / 1e6, 4), round(pos.y / 1e6, 4),
                               round(f.GetOrientationDegrees() % 360, 3), int(f.GetSide()))
    return o


base = 'runs/eval/%s/place-v2/NavigationThing_NavigationThing/%s'
ref = fps(base % ('placement-v4-place-v2-e7-r1', 'placed.kicad_pcb'))
res = {}
for r in ('joint-search-v2-place-v2-e7-r1', 'joint-search-v2-place-v2-e7-r2', 'joint-search-v2-place-v2-e7-r3',
          'placement-v4-place-v2-e7-r2', 'placement-v4-place-v2-e7-r3'):
    o = fps(base % (r, 'placed.kicad_pcb'))
    diff = [k for k in set(o) | set(ref) if o.get(k) != ref.get(k)]
    res[r] = {'n': len(o), 'differ': len(diff), 'ex': diff[:5]}
    print(r, res[r])
json.dump(res, open('runs/builder/pcb-uqzd/point2.json', 'w'))
