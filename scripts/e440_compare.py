"""E440: why the E322 trunk arm (T) has opens that the E315 designer-bus ceiling (A) does not.
Usage: python3 scripts/e440_compare.py   (reads runs/builder/e440/T_full.json, A autopsy; writes runs/builder/e440/s1.md)
For each extra open (T open that A routes): walk A's copper of that net from a to b (the designer-like path), find T copper
of other nets within clearance of it on the same layer (the blockers), and say how that blocker's T copper relates to A's
copper of the same net: other layer / same layer other gap / same place. mm = length of the path blocked."""
import json, math, re, sys, collections
R = 'runs/builder/'
CLR = 0.15


def parse(path):
    t = open(path).read()
    names = {int(n): s for n, s in re.findall(r'\(net (\d+) "([^"]*)"\)', t)}
    segs, vias = [], []
    for m in re.finditer(r'\(segment\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\)\s+\(width ([\d.]+)\)\s+(?:\(locked yes\)\s+)?\(layer "([^"]+)"\)\s+\(net (\d+)\)', t):
        x1, y1, x2, y2, w, l, n = m.groups()
        segs.append((float(x1), float(y1), float(x2), float(y2), float(w), l, names.get(int(n), '')))
    for m in re.finditer(r'\(via\s+\(at ([-\d.]+) ([-\d.]+)\)\s+\(size ([\d.]+)\)\s+(?:\(drill [\d.]+\)\s+)?(?:\(locked yes\)\s+)?\(layers[^)]*\)\s+(?:\(\w+ \w+\)\s+)*\(net (\d+)\)', t):
        x, y, s, n = m.groups()
        vias.append((float(x), float(y), float(s), names.get(int(n), '')))
    return segs, vias


def dseg(px, py, s):
    x1, y1, x2, y2 = s[:4]
    dx, dy = x2 - x1, y2 - y1
    L = dx * dx + dy * dy
    u = 0 if L == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
    return math.hypot(px - (x1 + u * dx), py - (y1 + u * dy))


def segdist(a, b):
    # approx distance between two segments by sampling a
    n = max(2, int(math.hypot(a[2] - a[0], a[3] - a[1]) / 0.2) + 1)
    return min(dseg(a[0] + (a[2] - a[0]) * i / (n - 1), a[1] + (a[3] - a[1]) * i / (n - 1), b) for i in range(n))


def build_index(segs):
    idx = collections.defaultdict(list)
    for i, s in enumerate(segs):
        for gx in range(int(min(s[0], s[2]) // 5) - 1, int(max(s[0], s[2]) // 5) + 2):
            for gy in range(int(min(s[1], s[3]) // 5) - 1, int(max(s[1], s[3]) // 5) + 2):
                idx[(gx, gy)].append(i)
    return idx


def near(idx, segs, s, r):
    out = set()
    for gx in range(int(min(s[0], s[2]) // 5) - 1, int(max(s[0], s[2]) // 5) + 2):
        for gy in range(int(min(s[1], s[3]) // 5) - 1, int(max(s[1], s[3]) // 5) + 2):
            out.update(idx.get((gx, gy), ()))
    return out


def path(net_segs, net_vias, a, b):
    """BFS over a net's copper from point a to point b; nodes = (x,y,layer) rounded. returns list of segments on the path."""
    def k(x, y):
        return (round(x, 2), round(y, 2))
    adj = collections.defaultdict(list)
    for s in net_segs:
        adj[(k(s[0], s[1]), s[5])].append((k(s[2], s[3]), s[5], s))
        adj[(k(s[2], s[3]), s[5])].append((k(s[0], s[1]), s[5], s))
    for v in net_vias:
        for l1 in ('F.Cu', 'B.Cu'):
            for l2 in ('F.Cu', 'B.Cu'):
                if l1 != l2:
                    adj[(k(v[0], v[1]), l1)].append((k(v[0], v[1]), l2, None))
    byxy = collections.defaultdict(set)
    for (xy, l) in list(adj):
        byxy[xy].add(l)
    for xy, ls in byxy.items():
        if len(ls) > 1:  # copper of both layers meets here: a via or a through-hole pad
            for l1 in ls:
                for l2 in ls:
                    if l1 != l2:
                        adj[(xy, l1)].append((xy, l2, None))
    starts = [n for n in adj if math.hypot(n[0][0] - a[0], n[0][1] - a[1]) < 0.3]
    goals = {n for n in adj if math.hypot(n[0][0] - b[0], n[0][1] - b[1]) < 0.3}
    prev = {n: None for n in starts}
    q = collections.deque(starts)
    end = None
    while q:
        n = q.popleft()
        if n in goals:
            end = n
            break
        for m, l, s in adj[n]:
            nn = (m, l)
            if nn not in prev:
                prev[nn] = (n, s)
                q.append(nn)
    if end is None:
        return None
    out = []
    n = end
    while prev[n] is not None:
        n, s = prev[n]
        if s:
            out.append(s)
    return out


def main():
    Tf = json.load(open(R + 'e440/T_full.json'))
    Af = json.load(open(R + 'e315/a_FIX/autopsy.json'))
    Tsegs, Tvias = parse(R + 'e322/T/routed.kicad_pcb')
    Asegs, Avias = parse(R + 'e315/a_FIX/routed.kicad_pcb')
    Aby = collections.defaultdict(list)
    Avby = collections.defaultdict(list)
    for s in Asegs:
        Aby[s[6]].append(s)
    for v in Avias:
        Avby[v[3]].append(v)
    Tidx = build_index(Tsegs)
    Aidx_net = {n: (v, build_index(v)) for n, v in Aby.items()}

    def same(p, q):
        return math.hypot(p[0] - q[0], p[1] - q[1]) < 0.6
    Aopen = list(Af['list'])
    extra = []
    for o in Tf['list']:
        hit = None
        for i, p in enumerate(Aopen):
            if p['net'] == o['net'] and ((same(p['a'], o['a']) and same(p['b'], o['b'])) or (same(p['a'], o['b']) and same(p['b'], o['a']))):
                hit = i
                break
        if hit is None:
            extra.append(o)
        else:
            Aopen.pop(hit)
    # net-level fallback: drop from extra as many as A still has unmatched opens on that net
    left = collections.Counter(p['net'] for p in Aopen)
    ex2 = []
    for o in extra:
        if left[o['net']] > 0:
            left[o['net']] -= 1
        else:
            ex2.append(o)
    extra = ex2
    buckets = collections.Counter()
    mm = collections.Counter()
    rows = []
    viab = collections.Counter()
    for o in extra:
        p = path(Aby.get(o['net'], []), Avby.get(o['net'], []), o['a'], o['b'])
        if p is None:
            buckets['e: no designer path found'] += 1
            rows.append((o['net'], o['length'], 'no A path', ''))
            continue
        w = collections.Counter()
        seen = set()
        names = collections.defaultdict(set)
        for ps in p:
            for j in near(Tidx, Tsegs, ps, 3):
                t = Tsegs[j]
                if t[6] == o['net'] or t[5] != ps[5]:
                    continue
                if segdist(ps, t) - (ps[4] + t[4]) / 2 < CLR:
                    # relation of blocker copper t to A copper of same net
                    an = Aidx_net.get(t[6])
                    mid = ((t[0] + t[2]) / 2, (t[1] + t[3]) / 2)
                    ms = (mid[0], mid[1], mid[0], mid[1])
                    ds_same = ds_oth = 9e9
                    if an:
                        for k in near(an[1], an[0], ms, 3):
                            a_ = an[0][k]
                            d = dseg(mid[0], mid[1], a_)
                            if a_[5] == t[5]:
                                ds_same = min(ds_same, d)
                            else:
                                ds_oth = min(ds_oth, d)
                    if ds_same <= 0.3:
                        c = 'c'
                    elif ds_same <= 3:
                        c = 'b'
                    elif ds_oth <= 3:
                        c = 'a'
                    else:
                        c = 'b'  # no designer copper near: another gap altogether
                    seglen = math.hypot(ps[2] - ps[0], ps[3] - ps[1])
                    if (id(ps), c) not in seen:
                        seen.add((id(ps), c))
                        w[c] += seglen
                    names[c].add(t[6])
                    dv = min([math.hypot(v[0] - mid[0], v[1] - mid[1]) for v in Avby.get(t[6], [])] or [9e9])
                    if dv <= 2:
                        viab[c] += 1
        if not w:
            c = 'd'
            buckets['d'] += 1
            mm['d'] += o['length']
            rows.append((o['net'], o['length'], 'd', ''))
        else:
            c = w.most_common(1)[0][0]
            buckets[c] += 1
            for k, v in w.items():
                mm[k] += v
            rows.append((o['net'], o['length'], c, ','.join(sorted(names[c]))[:60]))
    lab = {'a': '(a) trunk on other layer than designer', 'b': '(b) same layer, other gap', 'c': '(c) same place',
           'd': '(d) not blocked by a trunk (path in A is free of other-net T copper)'}
    out = ['# E440 s1: E322 trunk arm vs E315 designer-bus ceiling, Aleste (informational)',
           f"T opens {Tf['opens']} (classes {Tf['classes']}), A opens {Af['opens']}; extra opens (T open, A routed) {len(extra)}.",
           'Blocker = other-net T copper within 0.15 mm clearance of the designer path of the net (A copper a-to-b); open goes to the bucket with most blocked mm.',
           '', '| bucket | opens | blocked mm of designer path | blocking spots with a designer via within 2 mm |', '|---|---|---|---|']
    for c in 'abcd':
        out.append(f"| {lab[c]} | {buckets[c]} | {mm[c]:.1f} | {viab[c]} |")
    if buckets['e: no designer path found']:
        out.append(f"| (e) no designer path found in A | {buckets['e: no designer path found']} | - | - |")
    out += ['', 'Rows (net, open length mm, bucket, blocker nets):']
    out += [f"- {r[0]} {r[1]:.0f} {r[2]} {r[3]}" for r in rows[:60]]
    open(R + 'e440/s1.md', 'w').write('\n'.join(out) + '\n')
    print('\n'.join(out[:12]))


main()
