"""E477 s1: count-once pair-mm of 5 planned buses on designer / plan / final (v64 c3). usage: python3 scripts/e477_trace.py"""
import json, sys, math, pathlib, importlib.util
sp = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py'); a = importlib.util.module_from_spec(sp)
sys.modules['autopsy'] = a; sp.loader.exec_module(a)
R = pathlib.Path('runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2')
BUN = [('pcbench__Aleste-520EX_aleste', '1efb10c525127ea8', 'D65', 'D79'),
       ('pcbench__kitspace_Control_20Board', 'd67a34c80a99edb7', 'RC3', 'RC4'),
       ('pcbench__karabas-nano_karabas-nano-revB', 'c82febb9497cd46e', 'J5', 'RN5'),
       ('pcbench__karabas-nano_karabas-nano-revB', 'c82febb9497cd46e', 'J6', 'U2'),
       ('pcbench__karabas-nano_karabas-nano-revB', 'c82febb9497cd46e', 'J5', 'U6')]


def L(s):
    return math.hypot(s[2] - s[0], s[3] - s[1])


def cover(segs, ref, r=1.0):
    """mm of ref segs that have a seg of segs within r mm (any layer)"""
    tot = 0.0
    for s in ref:
        n = max(1, int(L(s) / 0.5)); h = L(s) / n
        for k in range(n):
            t = (k + .5) / n; px, py = s[0] + t * (s[2] - s[0]), s[1] + t * (s[3] - s[1])
            if any(a._pt_seg(px, py, o) <= r for o in segs):
                tot += h
    return tot


out = {}
for bn, key, ra, rb in BUN:
    p = R / bn / 's0'
    bi = a.parse_board(p / 'input.kicad_pcb'); b = a.parse_board(p / 'routed.kicad_pcb'); d = a.parse_board(a._designer(pathlib.Path('.'), bn))
    bs = a.find_bundles(bi, str(p / 'input.kicad_pcb'), a.ratsnest(bi, max_pads=5000))
    g = [x for x in bs if {x['a'], x['b']} == {ra, rb}]
    if not g:
        print('no bundle', ra, rb); continue
    g = max(g, key=lambda x: len(x['nets'])); ns = g['nets']; pp = min(g['pitch_a'], g['pitch_b'])
    pl = json.load(open('data/trunks/%s.json' % key)); li = {n: i for i, n in enumerate(bi['layers'])}
    ps = {}
    for s in pl['segments']:
        if s['net'] in ns:
            ps.setdefault(s['net'], []).append((s['a'][0], s['a'][1], s['b'][0], s['b'][1], s['w'], li[s['layer']]))
    ob, db = a._segs_by_net(b), a._segs_by_net(d)
    flat = lambda l: [tuple(x[:5]) + (0,) for x in l or []]
    pairs = [(ns[i], ns[i + 1]) for i in range(len(ns) - 1)]
    sbs = lambda A: sum(a._side_by_side(A.get(x), A.get(y), pitch=pp) for x, y in pairs)
    des, fin, plan = sbs(db), sbs(ob), sbs(ps)
    plan_any = sum(a._side_by_side(flat(ps.get(x)), flat(ps.get(y)), pitch=pp) for x, y in pairs)
    dl = {n: sum(L(s) for s in db.get(n, [])) for n in ns}
    pln = {n: {bi['layers'][ly]: round(sum(L(s) for s in ps[n] if s[5] == ly), 1) for ly in {s[5] for s in ps[n]}} for n in ns if n in ps}
    cov = {n: round(cover(ps.get(n, []), db.get(n, [])), 1) for n in ns}
    fcov = {n: round(cover(ob.get(n, []), ps.get(n, [])), 1) for n in ns}
    plen = {n: round(sum(L(s) for s in ps.get(n, [])), 1) for n in ns}
    layers = {n: sorted({bi['layers'][s[5]] for s in db.get(n, [])}) for n in ns}
    lay = 'lay' if plan <= 1.2 * fin else ('keep' if plan >= 2 * fin else 'mixed')
    r = dict(bundle='%s-%s' % (ra, rb), nets=ns, pitch=round(pp, 2), des=round(des), plan=round(plan), plan_any_layer=round(plan_any), imp='n/a',
             final=round(fin), plan_mm_layer=pln, plan_len=plen, des_len={k: round(v) for k, v in dl.items()}, des_layers=layers,
             plan_covers_des_mm=cov, final_keeps_plan_mm=fcov, lever=lay)
    out[r['bundle']] = r
    print(json.dumps({k: r[k] for k in ('bundle', 'des', 'plan', 'plan_any_layer', 'final', 'lever')}))
json.dump(out, open('runs/builder/e477/trace.json', 'w'), indent=1)
