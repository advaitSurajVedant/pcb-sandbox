"""E398: hand the most-crossed planned trunk runs back to Freerouting as plain nets.
Env PCB_E398_CUT=<json file> {"<board_key>": fraction}. For a board listed there, the runs of the stored plan are ranked by how many other
nets' pad-to-pad lines (min spanning tree, power/GND by name excluded) cross them (ties: longer first); the top round(N*fraction) runs are dropped.
Same ranking as scripts/e398_cross.py (step 1)."""
import itertools, json, math, os, re, tempfile

POWER = re.compile(r'^(A?GND\w*|VCC\w*|VDD\w*|\+?\d+V\d*|\+3V3|\+5V|VBUS|VSS\w*)$', re.I)


def _ccw(a, b, c):
    return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])


def inter(s, t):
    a, b = s
    c, d = t
    return _ccw(a, c, d) * _ccw(b, c, d) < 0 and _ccw(a, b, c) * _ccw(a, b, d) < 0


def mst(pts):
    if len(pts) < 2:
        return []
    inn, ed = {0}, []
    while len(inn) < len(pts):
        best = None
        for i in inn:
            for j in range(len(pts)):
                if j in inn:
                    continue
                d = math.dist(pts[i], pts[j])
                if best is None or d < best[0]:
                    best = (d, i, j)
        inn.add(best[2])
        ed.append((pts[best[1]], pts[best[2]]))
    return ed


def _pads_pcbnew(path):
    import pcbnew
    b = pcbnew.LoadBoard(str(path))
    nets = {}
    for p in b.GetPads():
        n = p.GetNetname()
        if n:
            pos = p.GetPosition()
            nets.setdefault(n, []).append((pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y)))
    return nets


def pads_by_net(path):
    """Pads per net. pcbnew lives in the system python, so under uv run it goes through /usr/bin/python3."""
    try:
        import pcbnew  # noqa: F401
        return _pads_pcbnew(path)
    except ImportError:
        pass
    import subprocess, sys
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.trunk_cut", "pads", str(path)],
                       capture_output=True, text=True, cwd=root, timeout=300)
    if r.returncode:
        raise RuntimeError("pads_by_net subprocess failed: " + r.stderr[-400:])
    return {n: [tuple(p) for p in ps] for n, ps in json.loads(r.stdout.splitlines()[-1]).items()}


if __name__ == "__main__":
    import sys
    if len(sys.argv) == 3 and sys.argv[1] == "pads":
        print(json.dumps(_pads_pcbnew(sys.argv[2])))


def runs_of(segs):
    """Merge collinear touching segments (same net+layer) into runs. Each run keeps 'idx' = indexes into segs."""
    items = [(s['net'], s['layer'], tuple(s['a']), tuple(s['b']), s['w']) for s in segs]
    par = list(range(len(items)))

    def f(i):
        while par[i] != i:
            par[i] = par[par[i]]
            i = par[i]
        return i
    ends = {}
    for i, (n, l, a, b, w) in enumerate(items):
        for p in (a, b):
            ends.setdefault((n, l, round(p[0], 2), round(p[1], 2)), []).append(i)
    for ids in ends.values():
        for i, j in itertools.combinations(ids, 2):
            a1, b1, a2, b2 = items[i][2], items[i][3], items[j][2], items[j][3]
            d1 = (b1[0] - a1[0], b1[1] - a1[1])
            d2 = (b2[0] - a2[0], b2[1] - a2[1])
            n1, n2 = math.hypot(*d1), math.hypot(*d2)
            if n1 < 1e-6 or n2 < 1e-6 or abs(d1[0] * d2[1] - d1[1] * d2[0]) / (n1 * n2) < 0.15:
                par[f(i)] = f(j)
    groups = {}
    for i in range(len(items)):
        groups.setdefault(f(i), []).append(i)
    runs = []
    for g in groups.values():
        ss = [(items[i][2], items[i][3]) for i in g]
        runs.append({'net': items[g[0]][0], 'layer': items[g[0]][1], 'segs': ss, 'idx': g, 'len': sum(math.dist(*s) for s in ss)})
    return runs


def rank(plan, pcb):
    """Runs of plan with 'cross' counts; returns (runs, order) with order = run indexes, most crossed first."""
    runs = runs_of(plan['segments'])
    pads = pads_by_net(pcb)
    edges = {n: mst(p) for n, p in pads.items() if not POWER.match(n) and len(p) > 1}
    for r in runs:
        cs = set()
        for n, es in edges.items():
            if n != r['net'] and any(inter(s, e) for s in r['segs'] for e in es):
                cs.add(n)
        r['cross'] = len(cs)
    return runs, sorted(range(len(runs)), key=lambda i: (-runs[i]['cross'], -runs[i]['len']))


def cut_plan(plan, pcb, frac):
    """(plan without the top round(N*frac) runs, dropped runs)."""
    runs, order = rank(plan, pcb)
    k = max(1, round(len(runs) * frac)) if frac > 0 else 0
    drop = [runs[i] for i in order[:k]]
    gone = {j for r in drop for j in r['idx']}
    new = dict(plan)
    new['segments'] = [s for j, s in enumerate(plan['segments']) if j not in gone]
    return new, drop


def _ends(segs):
    return {(round(p[0], 2), round(p[1], 2)) for s in segs for p in s}


def match_runs(runs, listed):
    """E417: for each listed run descriptor the best run of `runs` with the same net+layer (endpoint overlap >= 0.5); one run per entry."""
    got, used = [], set()
    for e in listed:
        le = _ends(e['segs'])
        best = None
        for i, r in enumerate(runs):
            if i in used or r['net'] != e['net'] or r['layer'] != e['layer']:
                continue
            re_ = _ends(r['segs'])
            sc = len(le & re_) / max(1, len(le | re_))
            if sc >= 0.5 and (best is None or sc > best[0]):
                best = (sc, i)
        if best:
            used.add(best[1])
            got.append(best[1])
    return got


def apply_list(path):
    """E417: env PCB_E417_CUT=<json> (data/e417_cut.json): drop only the listed blocker runs of the stored plan."""
    spec = os.environ.get("PCB_E417_CUT")
    if not spec or path is None:
        return path
    cfg = json.load(open(spec))
    plan = json.load(open(path))
    ent = cfg.get(plan.get("board_key"))
    if not ent:
        return path
    runs = runs_of(plan['segments'])
    hit = match_runs(runs, ent['runs'])
    gone = {j for i in hit for j in runs[i]['idx']}
    new = dict(plan)
    new['segments'] = [s for j, s in enumerate(plan['segments']) if j not in gone]
    out = os.path.join(tempfile.mkdtemp(prefix="e417-"), os.path.basename(path))
    json.dump(new, open(out, "w"))
    print("E417 cut: matched %d of %d listed runs, %.0f mm dropped" % (len(hit), len(ent['runs']), sum(runs[i]['len'] for i in hit)), flush=True)
    return out


def apply(path, pcb):
    """Called with the stored plan path; returns a path (the cut plan, or the same path if this board has no cut)."""
    spec = os.environ.get("PCB_E398_CUT")
    if not spec or path is None:
        return path
    cfg = json.load(open(spec))
    plan = json.load(open(path))
    frac = cfg.get(plan.get("board_key"))
    if not frac:
        return path
    new, drop = cut_plan(plan, pcb, float(frac))
    out = os.path.join(tempfile.mkdtemp(prefix="e398-"), os.path.basename(path))
    json.dump(new, open(out, "w"))
    print("E398 cut: %d runs, %.0f mm dropped" % (len(drop), sum(r['len'] for r in drop)), flush=True)
    return out
