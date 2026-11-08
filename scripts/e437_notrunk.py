"""E437 (E430 with the plan dir v63 really uses, data/trunks-v62, and suffix board match). E430: v63 run-3 lost designer side-by-side bundle length, split in-block / between blocks and by stage
(no-trunk / lay-failed = before Freerouting; FR-ripped / FR-moved = Freerouting+finisher+pours; v63 run had no PCB_STAGES snapshots).
Run with system python3 (pcbnew)."""
import json, sys, math, importlib.util
from pathlib import Path
import pcbnew
ROOT = Path(__file__).resolve().parents[1]


def load(name, p):
    s = importlib.util.spec_from_file_location(name, ROOT / p)
    m = importlib.util.module_from_spec(s)
    sys.modules[name] = m
    s.loader.exec_module(m)
    return m


a = load('autopsy', 'tools/autopsy.py')
src = (ROOT / 'scripts/e427_blocks.py').read_text().split('def seg_out')[0]
ns = {}
exec(src, ns)
blocks_for = ns['blocks_for']
RUN = ROOT / 'runs/eval/fr-keepout@v63-e14-c3/dev-v2-rs2'
CL = ['no-trunk', 'lay-failed', 'FR-ripped', 'FR-moved']
J = json.load(open(ROOT / 'runs/builder/e427/s1.json'))


def L(s):
    return sum(math.hypot(x[2] - x[0], x[3] - x[1]) for x in s or [])


def plan_for(name):
    for f in (ROOT / 'data/trunks-v62').glob('*.json'):
        d = json.loads(f.read_text())
        if name.endswith(d.get('board')):
            by = {}
            for s in d['segments']:
                by.setdefault(s['net'], []).append((s['a'][0], s['a'][1], s['b'][0], s['b'][1], s['w'], s['layer']))
            return by
    return {}


out = {}
for r in J:
    name = 'pcbench__' + r['board']
    sd = RUN / name / 's0'
    inp = str(sd / 'input.kicad_pcb')
    des = a._designer(ROOT, name)
    pb_ = pcbnew.LoadBoard(inp)
    fps = {x.GetReference(): x for x in pb_.GetFootprints()}
    blk, method = blocks_for(fps)
    nb = {}
    for ref, fp in fps.items():
        for p in fp.Pads():
            if p.GetNetname():
                nb.setdefault(p.GetNetname(), set()).add(blk[ref])
    bi = a.parse_board(Path(inp))
    bl = a.find_bundles(bi, inp, a.ratsnest(bi, max_pads=5000))
    db = a._segs_by_net(a.parse_board(des))
    fb = a._segs_by_net(a.parse_board(sd / 'routed.kicad_pcb'))
    pb = plan_for(name)
    agg = {w: dict(n=0, des=0., fin=0., **{k: 0. for k in CL}) for w in ('in', 'between')}
    for b in bl:
        N = b['nets']
        pp = min(b['pitch_a'], b['pitch_b'])
        u = set().union(*[nb.get(n, set()) for n in N])
        g = agg['in' if len(u) == 1 else 'between']
        g['n'] += 1
        for i in range(len(N) - 1):
            x, y = N[i], N[i + 1]
            dm = a._side_by_side(db.get(x), db.get(y), pitch=pp)
            mp = min(dm, a._side_by_side(pb.get(x), pb.get(y), pitch=pp))
            mf = min(dm, a._side_by_side(fb.get(x), fb.get(y), pitch=pp))
            g['des'] += dm
            g['fin'] += mf
            if dm - max(mp, mf) > 0:
                g['no-trunk' if (not pb.get(x) or not pb.get(y)) else 'lay-failed'] += dm - max(mp, mf)
            if mp - mf > 0:
                rip = any(pb.get(n) and L(fb.get(n)) < 0.6 * L(pb[n]) for n in (x, y))
                g['FR-ripped' if rip else 'FR-moved'] += mp - mf
    o = {w: {k: round(v) for k, v in g.items()} for w, g in agg.items()}
    for w in o:
        o[w]['lost'] = o[w]['des'] - o[w]['fin']
    o['method'] = method
    o['plan'] = bool(pb)
    out[r['board']] = o
(ROOT / 'runs/builder/e437/s1.json').write_text(json.dumps(out, indent=1))
T = {w: {k: sum(o[w][k] for o in out.values()) for k in ['n', 'des', 'fin', 'lost'] + CL} for w in ('in', 'between')}
print(json.dumps(T))
for n, o in out.items():
    print(n[:14], 'in', o['in']['n'], o['in']['lost'], 'btw', o['between']['n'], o['between']['lost'], 'plan', o['plan'])
