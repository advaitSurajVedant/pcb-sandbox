"""E438 s2: split E437's lay-failed mm (planned pairs: dm - max(plan, final)) into plan-short (plan segments shorter than
designer side-by-side) vs stage losses of planned length. Run with system python3 (pcbnew)."""
import json, sys, math, importlib.util
from pathlib import Path
import pcbnew
ROOT = Path(__file__).resolve().parents[1]
def load(name, p):
    s = importlib.util.spec_from_file_location(name, ROOT / p); m = importlib.util.module_from_spec(s)
    sys.modules[name] = m; s.loader.exec_module(m); return m
a = load('autopsy', 'tools/autopsy.py')
ns = {}; exec((ROOT / 'scripts/e427_blocks.py').read_text().split('def seg_out')[0], ns)
blocks_for = ns['blocks_for']
RUN = ROOT / 'runs/eval/fr-keepout@v63-e14-c3/dev-v2-rs2'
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
for board in ('Aleste-520EX_aleste', 'karabas-nano_karabas-nano-revB'):
    name = 'pcbench__' + board
    sd = RUN / name / 's0'; inp = str(sd / 'input.kicad_pcb')
    des = a._designer(ROOT, name)
    pb_ = pcbnew.LoadBoard(inp); fps = {x.GetReference(): x for x in pb_.GetFootprints()}
    blk, _ = blocks_for(fps)
    nb = {}
    for ref, fp in fps.items():
        for p in fp.Pads():
            if p.GetNetname(): nb.setdefault(p.GetNetname(), set()).add(blk[ref])
    bi = a.parse_board(Path(inp)); bl = a.find_bundles(bi, inp, a.ratsnest(bi, max_pads=5000))
    db = a._segs_by_net(a.parse_board(des))
    snaps = [('fr1', 'fr-work/p2-out-0.kicad_pcb'), ('fr2', 'fr-work/p2-out-1.kicad_pcb'), ('fr3', 'fr-work/p2-out-2.kicad_pcb'), ('final', 'routed.kicad_pcb')]
    snaps = [(k, p) for k, p in snaps if (sd / p).exists()]
    sb = {k: a._segs_by_net(a.parse_board(sd / p)) for k, p in snaps}
    pb = plan_for(name)
    lb = 'aleste' if 'Aleste' in board else 'karabas'
    lay = a._segs_by_net(a.parse_board(ROOT / 'runs/builder/e375/full' / lb / 'lay.kicad_pcb'))
    T = dict(trimmed=0., never_laid=0., kept_all_sbs=0., stored_sbs=0., designer_sbs=0., lay_failed=0., plan_short=0., planned_then_lost=0., plan_gap_unfilled=0.)
    st = {k: 0. for k, _ in snaps}
    for b in bl:
        N = b['nets']; pp = min(b['pitch_a'], b['pitch_b'])
        u = set().union(*[nb.get(n, set()) for n in N]); w = 'in' if len(u) == 1 else 'between'
        for x, y in zip(N, N[1:]):
            if not pb.get(x) or not pb.get(y): continue
            dm = a._side_by_side(db.get(x), db.get(y), pitch=pp)
            mp = min(dm, a._side_by_side(pb.get(x), pb.get(y), pitch=pp))
            m = {k: min(dm, a._side_by_side(s.get(x), s.get(y), pitch=pp)) for k, s in sb.items()}
            D = dm - max(mp, m['final'])
            if D <= 0: continue
            ml = min(dm, a._side_by_side(lay.get(x), lay.get(y), pitch=pp))
            T['lay_failed'] += D
            T['trimmed'] += max(0, ml - max(mp, m['final']))
            T['never_laid'] += dm - max(ml, mp, m['final'])
            T['kept_all_sbs'] += ml; T['stored_sbs'] += mp; T['designer_sbs'] += dm
            T['plan_short'] += dm - mp  # designer length the plan never had
            # stage that removed planned length: first stage where m < mp
            for k in m: st[k] += 0
            T['planned_then_lost'] += max(0, mp - m['final'])
            T.setdefault(w, 0.); T[w] += D
    out[board] = dict(T=T)
    print(board[:12], json.dumps({k: round(v) for k, v in T.items()}))
json.dump(out, open(ROOT / 'runs/builder/e438/s2.json', 'w'), indent=1)
