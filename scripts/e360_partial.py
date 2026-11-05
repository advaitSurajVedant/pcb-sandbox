import json
from pathlib import Path

R = Path('runs/builder/e360/lay')
rows = {}
for l in (R / 'rows.jsonl').read_text().splitlines():
    r = json.loads(l)
    if r.get('status', 'ok') == 'ok':
        rows.setdefault(r['board'], {})[r['arm']] = r


def fl(b, a):
    s = dict(same=0.0, other=0.0, neither=0.0)
    p = R / 'work' / b / a / 'legs348.jsonl'
    if not p.exists():
        return s
    for l in p.read_text().splitlines():
        for g in json.loads(l).get('legs', []):
            if g['ok']:
                continue
            rt = g['rt']
            k = 'same' if rt.get('noMgSame') else 'other' if rt.get('noMgOther') else 'neither'
            s[k] += g['mm']
    return {k: round(v) for k, v in s.items()}


out = ['board | cov SW1T/RES (cap1) | failed mm same/other/neither SW1T | RES | secs SW1T/RES']
tw = tr = n = 0
for b, d in sorted(rows.items()):
    if len(d) < 2:
        continue
    c = {a: min(1, d[a]['coverage']) for a in d}
    tw += c['SW1T']
    tr += c['RES']
    n += 1
    f = {a: fl(b, a) for a in d}
    x, y = f['SW1T'], f['RES']
    out.append(f"{b[:28]} | {c['SW1T']:.3f}/{c['RES']:.3f} | {x['same']}/{x['other']}/{x['neither']} | {y['same']}/{y['other']}/{y['neither']} | {d['SW1T']['secs']:.0f}/{d['RES']['secs']:.0f}")
out.append(f"paired {n}; mean cov SW1T {tw / max(n, 1):.3f} RES {tr / max(n, 1):.3f}")
Path('runs/builder/e360/partial.txt').write_text('\n'.join(out) + '\n')
