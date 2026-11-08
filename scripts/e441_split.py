"""E441: split E440's blocked Aleste opens by number of distinct trunk nets blocking the designer path, and gap state.
Usage: python3 scripts/e441_split.py  (writes runs/builder/e441/s1.md, rows.json)
Trunk copper = E322 kept.json segments (fixed, per-wire trunks). Reuses helpers of scripts/e440_compare.py."""
import json, math, re, collections, os
src = open('scripts/e440_compare.py').read().split('def main')[0]
exec(src)
os.makedirs(R + 'e441', exist_ok=True)
Tf = json.load(open(R + 'e440/T_full.json'))
Af = json.load(open(R + 'e315/a_FIX/autopsy.json'))
Tsegs, Tvias = parse(R + 'e322/T/routed.kicad_pcb')
Asegs, Avias = parse(R + 'e315/a_FIX/routed.kicad_pcb')
K = json.load(open(R + 'e322_s3/kept.json'))['segments']
TR = [(s['a'][0], s['a'][1], s['b'][0], s['b'][1], s['w'], s['layer'], s['net']) for s in K]
trnets = {s[6] for s in TR}
Aby = collections.defaultdict(list)
Avby = collections.defaultdict(list)
for s in Asegs:
    Aby[s[6]].append(s)
for v in Avias:
    Avby[v[3]].append(v)
Tidx = build_index(Tsegs)
TRidx = build_index(TR)
Aidx = {n: (v, build_index(v)) for n, v in Aby.items()}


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
left = collections.Counter(p['net'] for p in Aopen)
ex2 = []
for o in extra:
    if left[o['net']] > 0:
        left[o['net']] -= 1
    else:
        ex2.append(o)
extra = ex2


def blockers(p, segs, idx, skip):
    out = collections.defaultdict(list)
    for ps in p:
        for j in near(idx, segs, ps, 3):
            t = segs[j]
            if t[6] == skip or t[5] != ps[5]:
                continue
            if segdist(ps, t) - (ps[4] + t[4]) / 2 < CLR:
                out[t[6]].append(t)
    return out


def displaced(net, ts):
    """True if the blocker net has no designer copper where its trunk copper is (trunk moved into this gap)."""
    an = Aidx.get(net)
    if not an:
        return True
    for t in ts:
        mid = ((t[0] + t[2]) / 2, (t[1] + t[3]) / 2)
        ds = [dseg(mid[0], mid[1], an[0][k]) for k in near(an[1], an[0], (mid[0], mid[1], mid[0], mid[1]), 3) if an[0][k][5] == t[5]]
        if ds and min(ds) <= 0.3:
            return False
    return True


def bucket(n):
    return '0' if n == 0 else ('1' if n == 1 else ('2' if n == 2 else '3+'))


cells = collections.Counter()
rows = []
for o in extra:
    p = path(Aby.get(o['net'], []), Avby.get(o['net'], []), o['a'], o['b'])
    if p is None:
        cells[('nopath', '-', '0')] += 1
        rows.append({'net': o['net'], 'k': 'nopath'})
        continue
    tb = blockers(p, TR, TRidx, o['net'])
    ab = blockers(p, Tsegs, Tidx, o['net'])
    k = bucket(len(tb))
    ka = bucket(len(ab))
    if not tb:
        gap = 'no trunk in gap'
    else:
        gap = 'taken, trunk moved in' if any(displaced(m, ts) for m, ts in tb.items()) else 'taken, trunk at its designer spot'
    cells[(k, gap, ka)] += 1
    rows.append({'net': o['net'], 'len': o['length'], 'trunk_blockers': sorted(tb), 'all_blockers': len(ab), 'k': k,
                 'gap': gap, 'own_net_is_trunk': o['net'] in trnets})
json.dump(rows, open(R + 'e441/rows.json', 'w'))
kc = collections.Counter()
gc = collections.Counter()
for (k, g, ka), v in cells.items():
    kc[k] += v
    gc[g] += v
out = ['# E441 s1: how many trunk nets block each E440 extra open (Aleste, E322 T board vs E315 designer path; informational)',
       f'Extra opens {len(extra)} (E440 buckets a/b/c/e: 11/77/3/4). Trunk copper = E322 kept.json ({len(TR)} segments, {len(trnets)} nets). Blocker = trunk segment of another net within 0.15 mm of the designer path on its layer.',
       'Gap: "no trunk in gap" = no trunk blocks (only routed non-trunk copper does); "trunk moved in" = a blocking trunk net has no designer copper at that spot; "at its designer spot" = every blocking trunk sits where the designer put it.',
       '', '| trunk blockers | gap state | all-copper blockers 0 | 1 | 2 | 3+ | opens |', '|---|---|---|---|---|---|---|']
for k, g in sorted({(k, g) for k, g, _ in cells}):
    c = [cells.get((k, g, x), 0) for x in ('0', '1', '2', '3+')]
    out.append(f'| {k} | {g} | {c[0]} | {c[1]} | {c[2]} | {c[3]} | {sum(c)} |')
out += ['', 'By trunk blocker count: ' + ', '.join(f'{k}={kc[k]}' for k in ('0', '1', '2', '3+', 'nopath')),
        'By gap: ' + ', '.join(f'{g}={v}' for g, v in gc.items())]
open(R + 'e441/s1.md', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out[4:]))
