"""E477 s3: who sits in the lane of each planned bus wire in FR's ses (v64 c3). usage: python3 scripts/e477_s3.py
Per plan wire (plan layer): sample every 0.2 mm; covered = another net's ses wire/via within hw+hw2+0.2 mm; own = own-net ses wire within 0.3 mm.
Per bundle: crossing nets, mm covered, own mm kept, final state per net (open/routed, autopsy cause), RIP verdict. Out: runs/builder/e477/s3.json"""
import json, sys, math, pathlib, re, importlib.util
sp = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py'); a = importlib.util.module_from_spec(sp)
sys.modules['autopsy'] = a; sp.loader.exec_module(a)
R = pathlib.Path('runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2')
BUN = [('pcbench__Aleste-520EX_aleste', '1efb10c525127ea8', 'D65', 'D79'),
       ('pcbench__karabas-nano_karabas-nano-revB', 'c82febb9497cd46e', 'J5', 'RN5'),
       ('pcbench__karabas-nano_karabas-nano-revB', 'c82febb9497cd46e', 'J5', 'U6')]
TOK = re.compile(r'"[^"]*"|\(|\)|[^\s()"]+')
CLR = 0.2


def sexp(text):
    text = text.replace('(string_quote ")', '')
    st = [[]]
    for t in TOK.findall(text):
        if t == '(':
            st.append([])
        elif t == ')':
            if len(st) > 1:
                x = st.pop(); st[-1].append(x)
        else:
            st[-1].append(t[1:-1] if len(t) > 1 and t[0] == '"' else t)
    while len(st) > 1:
        x = st.pop(); st[-1].append(x)
    return st[0]


def walk(x, key):
    if isinstance(x, list):
        if x and x[0] == key:
            yield x
        for c in x:
            yield from walk(c, key)


def ses_items(tree, li, sc=0.0001):
    W, V = {}, {}
    for nt in walk(tree, 'network_out'):
        for nn in nt:
            if isinstance(nn, list) and nn and nn[0] == 'net':
                for c in nn:
                    if not isinstance(c, list) or not c:
                        continue
                    if c[0] == 'wire':
                        p = next(q for q in c if isinstance(q, list) and q[0] == 'path')
                        w = float(p[2]) * sc; ly = li.get(p[1], 0)
                        pts = [(float(p[i]) * sc, -float(p[i + 1]) * sc) for i in range(3, len(p) - 1, 2)]
                        for u, v in zip(pts, pts[1:]):
                            W.setdefault(nn[1], []).append((u, v, w, ly))
                    elif c[0] == 'via':
                        V.setdefault(nn[1], []).append((float(c[2]) * sc, -float(c[3]) * sc))
    return W, V


def dseg(p, u, v):
    dx, dy = v[0] - u[0], v[1] - u[1]; d = dx * dx + dy * dy
    t = 0 if d == 0 else max(0, min(1, ((p[0] - u[0]) * dx + (p[1] - u[1]) * dy) / d))
    return math.hypot(p[0] - u[0] - t * dx, p[1] - u[1] - t * dy)


out = {}; cache = {}
for bn, key, ra, rb in BUN:
    p = R / bn / 's0'
    bi = a.parse_board(p / 'input.kicad_pcb')
    bs = a.find_bundles(bi, str(p / 'input.kicad_pcb'), a.ratsnest(bi, max_pads=5000))
    g = max([x for x in bs if {x['a'], x['b']} == {ra, rb}], key=lambda x: len(x['nets']))
    ns = g['nets']
    li = {n: i for i, n in enumerate(bi['layers'])}
    if bn not in cache:
        tree = sexp(open(p / 'fr-work/board.ses').read())
        W, V = ses_items(tree, li)
        r = a.autopsy(str(p / 'routed.kicad_pcb'), str(p / 'input.kicad_pcb'))
        cache[bn] = (W, V, r)
    W, V, r = cache[bn]
    pl = json.load(open('data/trunks/%s.json' % key))
    per = {}; allcross = {}
    for n in ns:
        segs = [s for s in pl['segments'] if s['net'] == n]
        tot = cov = own = 0.0; cross = {}
        for s in segs:
            ly = li[s['layer']]; A, B = s['a'], s['b']; L = math.hypot(B[0] - A[0], B[1] - A[1]); k = max(1, int(L / 0.2))
            for i in range(k):
                t = (i + .5) / k; q = (A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1])); st = L / k; tot += st
                hit = None
                for m, ws in W.items():
                    if m == n:
                        continue
                    for u, v, w, wl in ws:
                        if wl == ly and dseg(q, u, v) < s['w'] / 2 + w / 2 + CLR:
                            hit = m; break
                    if hit:
                        break
                if not hit:
                    for m, vs in V.items():
                        if m != n and any(math.hypot(q[0] - x, q[1] - y) < s['w'] / 2 + 0.5 + CLR for x, y in vs):
                            hit = m; break
                if hit:
                    cov += st; cross[hit] = cross.get(hit, 0) + st
                if any(wl == ly and dseg(q, u, v) < 0.3 for u, v, w, wl in W.get(n, [])):
                    own += st
        opn = [o for o in r['list'] if o['net'] == n]
        per[n] = dict(plan_mm=round(tot, 1), covered_mm=round(cov, 1), own_kept_mm=round(own, 1), crossers=sorted(cross, key=lambda m: -cross[m])[:6],
                      n_crossers=len(cross), final=('open:' + ','.join(o['class'] for o in opn)) if opn else 'routed')
        for m, v in cross.items():
            allcross[m] = allcross.get(m, 0) + v
    T = sum(v['plan_mm'] for v in per.values()); C = sum(v['covered_mm'] for v in per.values()); O = sum(v['own_kept_mm'] for v in per.values())
    out['%s-%s' % (ra, rb)] = dict(board=bn, per=per, plan_mm=round(T), covered=round(C), own_kept=round(O), free_gone=round(T - C - O), distinct_crossers=len(allcross))
    print('%s-%s plan %d covered-by-others %d own-kept %d free-and-gone %d crossers %d' % (ra, rb, T, C, O, T - C - O, len(allcross)))
    for n, v in per.items():
        print('  ', n, v)
json.dump(out, open('runs/builder/e477/s3.json', 'w'), indent=1)
