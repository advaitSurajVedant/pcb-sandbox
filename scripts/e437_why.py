"""E437: for Aleste/karabas bundles with a net missing from the v62 plan: is the net in the v61 plan?"""
import json, sys, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]


def load(n, p):
    s = importlib.util.spec_from_file_location(n, ROOT / p)
    m = importlib.util.module_from_spec(s)
    sys.modules[n] = m
    s.loader.exec_module(m)
    return m


a = load('autopsy', 'tools/autopsy.py')
RUN = ROOT / 'runs/eval/fr-keepout@v63-e14-c3/dev-v2-rs2'


def plan(dirn, name):
    for f in (ROOT / dirn).glob('*.json'):
        d = json.loads(f.read_text())
        if name.endswith(d['board']):
            return {s['net'] for s in d['segments']}
    return set()


out = {}
for name in ('pcbench__Aleste-520EX_aleste', 'pcbench__karabas-nano_karabas-nano-revB'):
    sd = RUN / name / 's0'
    inp = str(sd / 'input.kicad_pcb')
    bi = a.parse_board(Path(inp))
    bl = a.find_bundles(bi, inp, a.ratsnest(bi, max_pads=5000))
    db = a._segs_by_net(a.parse_board(a._designer(ROOT, name)))
    p62, p61 = plan('data/trunks-v62', name), plan('data/trunks', name)
    rows = []
    for b in bl:
        N = b['nets']
        pp = min(b['pitch_a'], b['pitch_b'])
        tot = {'v61only': 0., 'neither': 0.}
        for x, y in zip(N, N[1:]):
            if x in p62 and y in p62:
                continue
            dm = a._side_by_side(db.get(x), db.get(y), pitch=pp)
            tot['v61only' if (x in p61 and y in p61) else 'neither'] += dm
        if tot['v61only'] + tot['neither'] > 0:
            rows.append(dict(n=len(N), v61only=round(tot['v61only']), neither=round(tot['neither']), nets=N[:3]))
    out[name] = rows
    print(name[9:20], 'bundles', len(rows), 'mm v61only', sum(r['v61only'] for r in rows), 'neither', sum(r['neither'] for r in rows), 'nets p62', len(p62), 'p61', len(p61))
json.dump(out, open(ROOT / 'runs/builder/e437/why.json', 'w'), indent=1)
