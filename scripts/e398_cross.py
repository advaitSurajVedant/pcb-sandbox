import json, re, math, itertools, os
import pcbnew

R = 'runs/autopsy/fr-keepout@v63-e14-c2/dev-v2-rs2/'
PLANS = {'pcbench__Aleste-520EX_aleste': '1efb10c525127ea8',
         'pcbench__karabas-nano_karabas-nano-revB': 'c82febb9497cd46e'}
POWER = re.compile(r'^(A?GND\w*|VCC\w*|VDD\w*|\+?\d+V\d*|\+3V3|\+5V|VBUS|VSS\w*)$', re.I)
OUT = 'runs/builder/e398/'
os.makedirs(OUT, exist_ok=True)


def ccw(a, b, c):
    return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])


def inter(s, t):
    a, b = s
    c, d = t
    return ccw(a, c, d) * ccw(b, c, d) < 0 and ccw(a, b, c) * ccw(a, b, d) < 0


def pdist(p, s):
    a, b = s
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def segdist(s, t):
    if inter(s, t):
        return 0.0
    return min(pdist(s[0], t), pdist(s[1], t), pdist(t[0], s), pdist(t[1], s))


def mst(pts):
    if len(pts) < 2:
        return []
    inn = {0}
    ed = []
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


def pads_by_net(path):
    b = pcbnew.LoadBoard(path)
    nets = {}
    for p in b.GetPads():
        n = p.GetNetname()
        if not n:
            continue
        pos = p.GetPosition()
        nets.setdefault(n, []).append((pcbnew.ToMM(pos.x), pcbnew.ToMM(pos.y)))
    return nets


def runs_of(segs):
    """segs: list of dicts for one board. Merge collinear touching segments (same net+layer) into runs."""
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
    for k, ids in ends.items():
        for i, j in itertools.combinations(ids, 2):
            a1, b1 = items[i][2], items[i][3]
            a2, b2 = items[j][2], items[j][3]
            d1 = (b1[0] - a1[0], b1[1] - a1[1])
            d2 = (b2[0] - a2[0], b2[1] - a2[1])
            n1, n2 = math.hypot(*d1), math.hypot(*d2)
            if n1 < 1e-6 or n2 < 1e-6:
                par[f(i)] = f(j)
                continue
            if abs(d1[0] * d2[1] - d1[1] * d2[0]) / (n1 * n2) < 0.15:
                par[f(i)] = f(j)
    groups = {}
    for i in range(len(items)):
        groups.setdefault(f(i), []).append(i)
    runs = []
    for g in groups.values():
        ss = [(items[i][2], items[i][3]) for i in g]
        pts = [p for s in ss for p in s]
        # extreme endpoints
        best = max(((math.dist(p, q), p, q) for p in pts for q in pts), key=lambda x: x[0])
        runs.append({'net': items[g[0]][0], 'layer': items[g[0]][1], 'w': items[g[0]][4],
                     'segs': ss, 'len': sum(math.dist(*s) for s in ss), 'n': len(g)})
    return runs


def main():
    summary = {}
    md = ['# E398 step 1: plan-time crossing count per trunk run (informational)\n',
          'Crossers = other nets (power/GND by name excluded) whose min-spanning-tree pad-to-pad line crosses any segment of the run (2D). Input board pads only.\n']
    for f in sorted(os.listdir(R)):
        if not f.startswith('pcbench__') or not f.endswith('.json'):
            continue
        d = json.load(open(R + f))
        b = d['board']
        if b not in PLANS:
            continue
        plan = json.load(open('data/trunks/%s.json' % PLANS[b]))
        runs = runs_of(plan['segments'])
        pads = pads_by_net(d['input'])
        edges = {n: mst(p) for n, p in pads.items() if not POWER.match(n) and len(p) > 1}
        for r in runs:
            cs = set()
            for n, es in edges.items():
                if n == r['net']:
                    continue
                if any(inter(s, e) for s in r['segs'] for e in es):
                    cs.add(n)
            r['cross'] = len(cs)
        # blocker runs
        tr = {r['net'] for r in runs}
        hit = []
        for x in d['list']:
            if x.get('class') != 'wires':
                continue
            ab = (tuple(x['a']), tuple(x['b']))
            for n in x['blockers']:
                if n not in tr:
                    continue
                cand = [(min(segdist(ab, s) for s in r['segs']), i) for i, r in enumerate(runs) if r['net'] == n]
                dd, i = min(cand)
                hit.append({'open': x['net'], 'blocker': n, 'run': i, 'dist': round(dd, 3)})
        order = sorted(range(len(runs)), key=lambda i: (-runs[i]['cross'], -runs[i]['len']))
        rank = {i: k for k, i in enumerate(order)}
        for h in hit:
            h['rank'] = rank[h['run']]
            h['cross'] = runs[h['run']]['cross']
        N = len(runs)
        nop = len({h['open'] for h in hit})
        tot_mm = sum(r['len'] for r in runs)
        blockruns = {h['run'] for h in hit}
        md.append('\n## %s\nruns %d, trunk %.0f mm, blocker instances %d on %d distinct runs\n' % (b[9:], N, tot_mm, len(hit), len(blockruns)))
        md.append('| cut (top % of runs) | runs cut | blocker instances caught | distinct runs caught | trunk mm cut |\n|-|-|-|-|-|')
        rows = []
        for pct in (5, 10, 20, 30, 40, 50):
            k = max(1, round(N * pct / 100))
            top = set(order[:k])
            # ties: include all with cross >= threshold
            thr = runs[order[k - 1]]['cross']
            c = sum(h['run'] in top for h in hit)
            co = len({h['open'] for h in hit if h['run'] in top})
            md.append('| %d | %d | %d (opens %d/%d) | %d | %.0f |' % (pct, len(top), c, co, nop, len(top & blockruns), sum(runs[i]['len'] for i in top)))
            rows.append({'pct': pct, 'runs': len(top), 'caught': c, 'opens': co, 'caught_runs': len(top & blockruns), 'mm': round(sum(runs[i]['len'] for i in top), 1), 'thr': thr})
        md.append('\nBlocker instances (rank 0 = most crossed):\n')
        md.append('| open net | blocker | run | dist mm | crossers | rank/%d |\n|-|-|-|-|-|-|' % N)
        for h in sorted(hit, key=lambda h: h['rank']):
            md.append('| %s | %s | %d | %s | %d | %d |' % (h['open'], h['blocker'], h['run'], h['dist'], h['cross'], h['rank']))
        top10 = [(runs[i]['net'], runs[i]['layer'], round(runs[i]['len'], 1), runs[i]['cross']) for i in order[:10]]
        md.append('\nTop 10 runs: ' + '; '.join('%s %s %smm x%d' % t for t in top10))
        summary[b] = {'runs': N, 'trunk_mm': round(tot_mm, 1), 'hits': hit, 'cuts': rows,
                      'runs_ranked': [{'net': runs[i]['net'], 'layer': runs[i]['layer'], 'mm': round(runs[i]['len'], 1), 'cross': runs[i]['cross'], 'idx': i} for i in order]}
    open(OUT + 'crossings.md', 'w').write('\n'.join(md) + '\n')
    json.dump(summary, open(OUT + 'crossings.json', 'w'))
    allh = sum(len(v['hits']) for v in summary.values())
    print('blocker instances', allh)
    for b, v in summary.items():
        print(b[9:30], v['runs'], round(v['trunk_mm']), len({h['open'] for h in v['hits']}), [(c['pct'], c['opens'], c['caught'], c['mm']) for c in v['cuts']])


main()
