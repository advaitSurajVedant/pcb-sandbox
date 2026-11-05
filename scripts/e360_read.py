import json, sys
from pathlib import Path
sys.path.insert(0, 'scripts')
from e352_table_cls import lcls
R = Path('runs/builder/e360/lay')
rows = {}
for l in (R / 'rows.jsonl').read_text().splitlines():
    r = json.loads(l)
    rows.setdefault(r['board'], {})[r['arm']] = r
CL = ['same_bundle_other_net_legs', 'own_earlier_legs_other', 'own_net_legs(bug)']
def fl(b, a):
    s = {}
    p = R / 'work' / b / a / 'legs348.jsonl'
    if not p.exists(): return s
    for l in p.read_text().splitlines():
        for g in json.loads(l).get('legs', []):
            if not g['ok']:
                k = lcls(g['rt']); s[k] = s.get(k, 0) + g['mm']
    return s
tot = {a: dict(kept=0, des=0, cov=0, n=0, secs=0, maxs=0, clr=0, bad=0, cls={}) for a in ('SW1T', 'RES')}
out = ['board | cov SW1T/RES | own-bundle(noMgOther) mm S/R | other cls mm S/R | secs S/R | clr S/R']
for b in sorted(rows):
    d = rows[b]
    for a in tot:
        r = d.get(a)
        if not r or r.get('status') != 'ok': tot[a]['bad'] += 1; continue
        t = tot[a]; t['kept'] += r['kept_mm'] or 0; t['des'] += r['designer_mm'] or 0; t['cov'] += min(1, r['coverage'] or 0); t['n'] += 1
        t['secs'] += r['secs']; t['maxs'] = max(t['maxs'], r['secs']); t['clr'] += r.get('clr_errs') or 0
        for k, v in fl(b, a).items(): t['cls'][k] = t['cls'].get(k, 0) + v
    if len(d) == 2 and all(d[a].get('status') == 'ok' for a in d):
        f = {a: fl(b, a) for a in d}
        o = lambda a: round(f[a].get('same_bundle_other_net_legs', 0))
        x = lambda a: round(sum(v for k, v in f[a].items() if k != 'same_bundle_other_net_legs'))
        gate = b.split('_')[0] in ('Aleste', 'karabas-nano', 'Control', 'srambo') or b.startswith(('Aleste', 'karabas', 'Control_20', 'srambo_1', 'decel', 'headstage', 'poncho'))
        out.append(f"{b[:26]} | {min(1,d['SW1T']['coverage'] or 0):.2f}/{min(1,d['RES']['coverage'] or 0):.2f} | {o('SW1T')}/{o('RES')} | {x('SW1T')}/{x('RES')} | {d['SW1T']['secs']:.0f}/{d['RES']['secs']:.0f} | {d['SW1T'].get('clr_errs')}/{d['RES'].get('clr_errs')}" + (' *' if gate else ''))
for a, t in tot.items():
    out.append(f"{a}: n={t['n']} bad={t['bad']} pooled sbs={t['kept']/max(t['des'],1):.3f} meancov={t['cov']/max(t['n'],1):.3f} maxsecs={t['maxs']:.0f} sumsecs={t['secs']:.0f} clr={t['clr']} cls_mm={ {k: round(v) for k, v in t['cls'].items()} }")
Path('runs/builder/e360/read.txt').write_text('\n'.join(out) + '\n')
print('\n'.join(out[-2:]))
