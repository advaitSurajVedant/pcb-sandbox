"""E476: count-once side-by-side gap per board and bundle, v64 run 3 (c3, s0). Each adjacent net pair counted once,
assigned to the bundle where the designer keeps the most of it. usage: python3 scripts/e476_gap.py [board-substring]"""
import json, sys, pathlib, importlib.util, glob
sp = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py'); a = importlib.util.module_from_spec(sp)
sys.modules['autopsy'] = a; sp.loader.exec_module(a)
RUN = pathlib.Path('runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2')
plan = {}
for f in glob.glob('data/trunks/*.json'):
    d = json.load(open(f))
    plan[d['board'].replace('pcbench__', '')] = {s['net'] for s in d['segments']}
only = sys.argv[1] if len(sys.argv) > 1 else ''
out, tot = {}, dict(des=0.0, ours=0.0, gap=0.0, pl=0.0)
for bd in sorted(RUN.iterdir()):
    if only not in bd.name:
        continue
    inp, rt = bd / 's0/input.kicad_pcb', bd / 's0/routed.kicad_pcb'
    des = a._designer(pathlib.Path('.'), bd.name)
    if not inp.exists() or not rt.exists() or not des:
        continue
    try:
        bi = a.parse_board(inp); b = a.parse_board(rt); d = a.parse_board(des)
        bundles = a.find_bundles(bi, str(inp), a.ratsnest(bi, max_pads=5000))
    except Exception as e:
        print(bd.name, 'ERR', str(e)[:60]); continue
    ob, db = a._segs_by_net(b), a._segs_by_net(d)
    pl = plan.get(bd.name.replace('pcbench__', ''), set())
    best = {}   # net pair -> (des, ours, bundle idx)
    for bi_i, g in enumerate(bundles):
        ns = g['nets']; pp = min(g['pitch_a'], g['pitch_b'])
        for i in range(len(ns) - 1):
            k = tuple(sorted((ns[i], ns[i + 1])))
            dm = a._side_by_side(db.get(ns[i]), db.get(ns[i + 1]), pitch=pp)
            if k not in best or dm > best[k][0]:
                best[k] = (dm, a._side_by_side(ob.get(ns[i]), ob.get(ns[i + 1]), pitch=pp), bi_i)
    per = {}
    for k, (dm, om, bi_i) in best.items():
        r = per.setdefault(bi_i, dict(a=bundles[bi_i]['a'], b=bundles[bi_i]['b'], nets=set(), des=0.0, ours=0.0, gap=0.0, pl=0.0))
        gp = max(dm - om, 0.0)
        r['nets'].update(k); r['des'] += dm; r['ours'] += om; r['gap'] += gp
        if k[0] in pl and k[1] in pl:
            r['pl'] += gp
    rows = sorted(per.values(), key=lambda r: -r['gap'])
    B = dict(des=sum(r['des'] for r in rows), ours=sum(r['ours'] for r in rows), gap=sum(r['gap'] for r in rows), pl=sum(r['pl'] for r in rows))
    for r in rows:
        r['nets'] = sorted(r['nets'])
    out[bd.name] = dict(B, plan_nets=len(pl), bundles=len(bundles), rows=[{k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.items()} for r in rows])
    for k in tot:
        tot[k] += B[k]
    print(bd.name[8:40], 'des %.0f ours %.0f gap %.0f planned %.0f' % (B['des'], B['ours'], B['gap'], B['pl']), flush=True)
out['_total'] = tot
json.dump(out, open('runs/builder/e476/gap.json' if not only else 'runs/builder/e476/gap_%s.json' % only[:12], 'w'), indent=1, default=str)
print('TOTAL', {k: round(v) for k, v in tot.items()})
