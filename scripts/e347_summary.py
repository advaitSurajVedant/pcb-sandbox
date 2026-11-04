"""E347 step 1: table of arms P2 (replay), SP, CP, LP -> runs/builder/e347/step1.txt; DRC clearance on 4 boards."""
import json, os, subprocess, glob, collections, math
d = 'runs/builder/e346/'
arms = [('P2', 'rows_P2.jsonl'), ('SP', 'rows_SP.jsonl'), ('CP', 'rows_CP.jsonl'), ('LP', 'rows_LP.jsonl')]
R = {k: {r['board']: r for r in map(json.loads, open(d + f)) if r.get('board')} for k, f in arms}
cv = lambda x: x['O'] / x['D'] if x['D'] else None
out = ['board | des mm | ' + ' | '.join(k + ' kept/cov' for k, _ in arms)]
T = {k: [0, 0, {}] for k, _ in arms}
for n in sorted(R['P2']):
    row = [n[:38].ljust(38), '%7.0f' % R['P2'][n]['des']]
    for k, _ in arms:
        r = R[k].get(n)
        if not r:
            row.append('-'); continue
        c = cv(r)
        row.append('%7.0f/%s' % (r['kept'], '  - ' if c is None else '%.2f' % c))
        T[k][0] += r['kept']; T[k][1] += r['des']
        if c is not None:
            T[k][2][n] = c
    out.append(' '.join(row))
for k, _ in arms:
    c = T[k][2]
    out.append('%s pooled side-by-side %.3f mean cov %.3f (n=%d)' % (k, T[k][0] / T[k][1], sum(c.values()) / len(c), len(c)))


def sign(a, b):
    ns = [n for n in T[a][2] if n in T[b][2]]
    w = sum(T[a][2][n] > T[b][2][n] + 1e-9 for n in ns); l = sum(T[a][2][n] < T[b][2][n] - 1e-9 for n in ns)
    m = w + l
    p = sum(math.comb(m, i) for i in range(min(w, l) + 1)) * 2 / 2 ** m if m else 1
    dm = sum(T[a][2][n] - T[b][2][n] for n in ns) / len(ns)
    return 'sign %s vs %s: %d wins %d losses, mean cov diff %+.3f, two-sided p=%.3f' % (a, b, w, l, dm, min(p, 1))


for a, b in (('CP', 'SP'), ('LP', 'SP'), ('CP', 'LP')):
    out.append(sign(a, b))
tmp = os.environ.get('TMPDIR', '/tmp')
for key in ('Aleste', 'karabas-nano', 'Control_20Board', 'srambo_1_'):
    for b in glob.glob(d + 'lay/work/*' + key + '*'):
        res = {}
        for arm in ('SP', 'CP', 'LP', 'P2'):
            js = tmp + '/drc347.json'
            subprocess.run(['tools/kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-error', '-o', js, b + '/' + arm + '/lay.kicad_pcb'], capture_output=True, timeout=300)
            try:
                c = collections.Counter(x['type'] for x in json.load(open(js))['violations'])
                res[arm] = c.get('clearance', 0)
            except Exception as e:
                res[arm] = 'err'
        out.append('DRC clearance ' + os.path.basename(b) + ' ' + json.dumps(res))
os.makedirs('runs/builder/e347', exist_ok=True)
open('runs/builder/e347/step1.txt', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out[-12:]))
