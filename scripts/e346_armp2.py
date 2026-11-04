"""Join rows (R), rows_P, rows_P2 into runs/builder/e346/armP2.txt."""
import json
d = 'runs/builder/e346/'
R = {}
for f, k in (('rows.jsonl', 'R'), ('rows_P.jsonl', 'P'), ('rows_P2.jsonl', 'P2')):
    R[k] = {r['board']: r for r in map(json.loads, open(d + f)) if r.get('board')}
cv = lambda x: x['O'] / x['D'] if x['D'] else None
out = ['board | des | R kept/cov | P kept/cov | P2 kept/cov']
T = {k: [0, 0, []] for k in R}
for n in sorted(R['R']):
    row = [n[:38].ljust(38), '%7.0f' % R['R'][n]['des']]
    for k in R:
        r = R[k].get(n)
        if not r:
            row.append('-'); continue
        c = cv(r)
        row.append('%7.0f/%s' % (r['kept'], '  - ' if c is None else '%.2f' % c))
        T[k][0] += r['kept']; T[k][1] += r['des']
        if c is not None:
            T[k][2].append(c)
    out.append(' '.join(row))
for k in R:
    out.append('%s pooled side-by-side %.3f mean cov %.3f (n=%d)' % (k, T[k][0] / T[k][1], sum(T[k][2]) / len(T[k][2]), len(T[k][2])))
open(d + 'armP2.txt', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out[-3:]))
