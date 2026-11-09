"""E477 s2: pair-mm of 5 planned buses at every pipeline column. usage: python3 scripts/e477_s2.py
Columns: plan json / board.dsn (hand to FR) / board.ses (FR returns) / stages 01..11 / final (v64 c3).
Stage runs: Aleste e429/r2, karabas e439/c1, Control e403/run (all on the plan store data/trunks)."""
import json, sys, math, pathlib, re, importlib.util
sp = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py'); a = importlib.util.module_from_spec(sp)
sys.modules['autopsy'] = a; sp.loader.exec_module(a)
R = pathlib.Path('runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2')
BR = pathlib.Path('runs/builder')
BUN = [('pcbench__Aleste-520EX_aleste', '1efb10c525127ea8', 'D65', 'D79', BR / 'e429/r2/work/Aleste-520EX_aleste/stages'),
       ('pcbench__kitspace_Control_20Board', 'd67a34c80a99edb7', 'RC3', 'RC4', BR / 'e403/run/control/stages'),
       ('pcbench__karabas-nano_karabas-nano-revB', 'c82febb9497cd46e', 'J5', 'RN5', BR / 'e439/c1/work/plain-karabas-nano_karabas-nano-revB/stages'),
       ('pcbench__karabas-nano_karabas-nano-revB', 'c82febb9497cd46e', 'J6', 'U2', BR / 'e439/c1/work/plain-karabas-nano_karabas-nano-revB/stages'),
       ('pcbench__karabas-nano_karabas-nano-revB', 'c82febb9497cd46e', 'J5', 'U6', BR / 'e439/c1/work/plain-karabas-nano_karabas-nano-revB/stages')]
TOK = re.compile(r'"[^"]*"|\(|\)|[^\s()"]+')


def sexp(text):
    """real s-expression parser -> nested lists (strings unquoted)"""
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


def wires_of(tree, scale, li, ses):
    """{net: [(x1,y1,x2,y2,w,layer)]} from a dsn or ses tree (y flipped to KiCad y-down); scale = mm per unit"""
    out = {}; ty = {}
    for wi in walk(tree, 'wire'):
        net = next((c[1] for c in wi if isinstance(c, list) and c and c[0] == 'net'), None)
        pth = next((c for c in wi if isinstance(c, list) and c and c[0] == 'path'), None)
        if pth is None:
            continue
        if net is None:
            continue
        ty.setdefault(net, set()).add(next((c[1] for c in wi if isinstance(c, list) and c and c[0] == 'type'), 'none'))
        ly = li.get(pth[1], 0); w = float(pth[2]) * scale
        pts = [(float(pth[i]) * scale, -float(pth[i + 1]) * scale) for i in range(3, len(pth) - 1, 2)]
        for p, q in zip(pts, pts[1:]):
            out.setdefault(net, []).append((p[0], p[1], q[0], q[1], w, ly))
    return out, ty


def ses_wires(tree, scale, li):
    out = {}
    for nt in walk(tree, 'network_out'):
        for nn in nt:
            if isinstance(nn, list) and nn and nn[0] == 'net':
                sub = [c for c in nn if isinstance(c, list) and c and c[0] == 'wire']
                for wi in sub:
                    pth = next(c for c in wi if isinstance(c, list) and c[0] == 'path')
                    ly = li.get(pth[1], 0); w = float(pth[2]) * scale
                    pts = [(float(pth[i]) * scale, -float(pth[i + 1]) * scale) for i in range(3, len(pth) - 1, 2)]
                    for p, q in zip(pts, pts[1:]):
                        out.setdefault(nn[1], []).append((p[0], p[1], q[0], q[1], w, ly))
    return out


def L(s):
    return math.hypot(s[2] - s[0], s[3] - s[1])


def mm(A, ns):
    return {n: round(sum(L(s) for s in A.get(n, [])), 1) for n in ns}


out = {}; cache = {}
for bn, key, ra, rb, sdir in BUN:
    p = R / bn / 's0'
    bi = a.parse_board(p / 'input.kicad_pcb')
    bs = a.find_bundles(bi, str(p / 'input.kicad_pcb'), a.ratsnest(bi, max_pads=5000))
    g = max([x for x in bs if {x['a'], x['b']} == {ra, rb}], key=lambda x: len(x['nets']))
    ns = g['nets']; pp = min(g['pitch_a'], g['pitch_b'])
    li = {n: i for i, n in enumerate(bi['layers'])}
    pl = json.load(open('data/trunks/%s.json' % key))
    plan = {}
    for s in pl['segments']:
        if s['net'] in ns:
            plan.setdefault(s['net'], []).append((s['a'][0], s['a'][1], s['b'][0], s['b'][1], s['w'], li[s['layer']]))
    cols = {'plan': plan}
    fw = p / 'fr-work'
    if bn not in cache:
        cache[bn] = (sexp(open(fw / 'board.dsn').read()), sexp(open(fw / 'board.ses').read()))
    dtree, stree = cache[bn]
    dw, ty = wires_of(dtree, 0.001, li, False)
    cols['dsn'] = {n: dw.get(n, []) for n in ns}
    cols['ses'] = ses_wires(stree, 0.0001, li)
    types = {n: sorted(ty.get(n, {'-'})) for n in ns}
    for f in sorted(sdir.glob('*.kicad_pcb')):
        cols[f.stem] = a._segs_by_net(a.parse_board(f))
    cols['final'] = a._segs_by_net(a.parse_board(p / 'routed.kicad_pcb'))
    pairs = [(ns[i], ns[i + 1]) for i in range(len(ns) - 1)]
    row = {}
    for c, A in cols.items():
        row[c] = dict(pair=round(sum(a._side_by_side(A.get(x), A.get(y), pitch=pp) for x, y in pairs)), mm=mm(A, ns))
    # E465: plan wire ends short of pins
    pads = {}
    for pd in bi['pads']:
        pass
    r = dict(bundle='%s-%s' % (ra, rb), nets=ns, pitch=round(pp, 2), dsn_wire_types=types, cols=row)
    out[r['bundle']] = r
    print(r['bundle'], ' '.join('%s=%d' % (c, v['pair']) for c, v in row.items()))
json.dump(out, open('runs/builder/e477/s2.json', 'w'), indent=1)
