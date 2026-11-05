"""E364 step 3 read: RESF (job34) vs SW1T (E360 lay rows). Partial if fewer than 34 boards."""
import json, sys
from pathlib import Path
sys.path.insert(0, 'scripts')
from e352_table_cls import lcls
S = Path('runs/builder/e360/lay'); R = Path('runs/builder/e364/job34_resf')


def rows(p, arm=None):
    d = {}
    for l in (p / 'rows.jsonl').read_text().splitlines():
        r = json.loads(l)
        if arm is None or r['arm'] == arm:
            d[r['board']] = r
    return d


sw, rf = rows(S, 'SW1T'), rows(R)


def fl(root, b, a):
    s = {}
    mp = 0
    p = root / 'work' / b / a / 'legs348.jsonl'
    if p.exists():
        for l in p.read_text().splitlines():
            for g in json.loads(l).get('legs', []):
                if not g['ok']:
                    k = lcls(g['rt'])
                    s[k] = s.get(k, 0) + g['mm']
                    mp += g.get('why') == 'max_pops'
    return s, mp


T = {a: dict(kept=0, des=0, own=0, mp=0, maxs=0, n=0) for a in ('SW1T', 'RESF')}
out = ['board | sbs share S/R | own-bundle failed mm S/R | max_pops legs S/R | lay s S/R']
names = sorted(b for b in rf if rf[b].get('status') == 'ok' and b in sw and sw[b].get('status') == 'ok')
for b in names:
    sh = []; ow = []; mpl = []; sc = []
    for a, root, d in (('SW1T', S, sw), ('RESF', R, rf)):
        r = d[b]
        f, mp = fl(root, b, a)
        o = f.get('same_bundle_other_net_legs', 0)
        t = T[a]
        t['kept'] += r['kept_mm'] or 0; t['des'] += r['designer_mm'] or 0; t['own'] += o
        t['mp'] += mp; t['maxs'] = max(t['maxs'], r['secs']); t['n'] += 1
        sh.append(f"{(r['kept_mm'] or 0)/max(r['designer_mm'] or 1, 1):.2f}")
        ow.append(str(round(o))); mpl.append(str(mp)); sc.append(str(round(r['secs'])))
    out.append(' | '.join([b[:26], '/'.join(sh), '/'.join(ow), '/'.join(mpl), '/'.join(sc)]))
g = {a: t['kept'] / max(t['des'], 1) for a, t in T.items()}
ok = (T['RESF']['own'] <= T['SW1T']['own'] / 2 and g['RESF'] >= .20
      and g['RESF'] >= g['SW1T'] + .02 and T['RESF']['maxs'] <= 1200)
out.append(f"GATE ({'PARTIAL ' if len(rf) < 34 else ''}n={len(names)} of 34): own S={T['SW1T']['own']:.0f} "
           f"R={T['RESF']['own']:.0f} | pooled sbs S={g['SW1T']:.3f} R={g['RESF']:.3f} | max_pops legs "
           f"S={T['SW1T']['mp']} R={T['RESF']['mp']} | max lay s R={T['RESF']['maxs']:.0f} => {'PASS' if ok else 'FAIL'}")
Path('runs/builder/e364/read.txt').write_text('\n'.join(out) + '\n')
print(out[-1])
