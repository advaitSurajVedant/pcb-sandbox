"""E477 s2 (b): free wire ends of plan / dsn wires vs nearest same-net pad centre (E465 short-end check). Reuses e477_s2 helpers."""
import json, math, pathlib, re, sys, importlib.util
src = open('scripts/e477_s2.py').read().split("\nout = {}; cache = {}")[0]
exec(compile(src, 'e477_s2_head', 'exec'))


def free_ends(segs):
    cnt = {}
    for s in segs:
        for e in ((round(s[0], 2), round(s[1], 2), s[5]), (round(s[2], 2), round(s[3], 2), s[5])):
            cnt[e] = cnt.get(e, 0) + 1
    return [e for e, c in cnt.items() if c == 1]


res = {}
for bn, key, ra, rb, sdir in BUN:
    p = R / bn / 's0'; bi = a.parse_board(p / 'input.kicad_pcb')
    bs = a.find_bundles(bi, str(p / 'input.kicad_pcb'), a.ratsnest(bi, max_pads=5000))
    ns = max([x for x in bs if {x['a'], x['b']} == {ra, rb}], key=lambda x: len(x['nets']))['nets']
    li = {n: i for i, n in enumerate(bi['layers'])}
    pl = json.load(open('data/trunks/%s.json' % key)); ps = {}
    for s in pl['segments']:
        if s['net'] in ns:
            ps.setdefault(s['net'], []).append((s['a'][0], s['a'][1], s['b'][0], s['b'][1], s['w'], li[s['layer']]))
    dw, _ = wires_of(sexp(open(p / 'fr-work/board.dsn').read()), 0.001, li, False)
    for col, A in (('plan', ps), ('dsn', dw)):
        ds = []
        for n in ns:
            pads = [q for q in bi['pads'] if bi['nets'][q[7]] == n]
            for e in free_ends(A.get(n, [])):
                ds.append(round(min((math.hypot(e[0] - q[0], e[1] - q[1]) for q in pads), default=-1), 2))
        res['%s-%s %s' % (ra, rb, col)] = dict(free_ends=len(ds), short_gt0p05=sum(1 for d in ds if d > 0.05), max=max(ds, default=0), dists=sorted(ds)[-6:])
json.dump(res, open('runs/builder/e477/s2_ends.json', 'w'), indent=1)
for k, v in res.items():
    print(k, v['free_ends'], v['short_gt0p05'], v['max'])
