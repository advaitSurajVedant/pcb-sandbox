"""E351 step 1: arms P2(R), SP, RN, SN -> runs/builder/e351/step1.txt"""
import json, os, re, glob, subprocess, collections, math
d = 'runs/builder/e346/'
arms = ['SF', 'CF', 'SNF']
R = {k: {r['board']: r for r in map(json.loads, open(d + 'rows_%s.jsonl' % k)) if r.get('board')} for k in arms}
cv = lambda x: x['O'] / x['D'] if x['D'] else None
C = {k: {n: cv(r) for n, r in R[k].items() if cv(r) is not None} for k in arms}
out = ['NOTE: E350 left SF pooled side-by-side under .15 (.127 in E350); old E347 path +.018, old E349 layers +.015 (mean coverage, on the unfixed search, SP mean .290)']
for k in arms:
    ks = sum(r['kept'] for r in R[k].values()); ds = sum(r['des'] for r in R[k].values())
    out.append('%s pooled side-by-side %.3f mean cov %.3f (n=%d)' % (k, ks / ds, sum(C[k].values()) / len(C[k]), len(C[k])))


def diff(a, b):
    ns = [n for n in C[a] if n in C[b]]
    return sum(C[a][n] - C[b][n] for n in ns) / len(ns), len(ns)


for a, b, nm in (('CF', 'SF', 'path CF-SF'), ('SF', 'SNF', 'layers SF-SNF')):
    m, n = diff(a, b)
    out.append('%s mean coverage diff %+.3f on %d common boards: gate >= .10 %s' % (nm, m, n, 'PASS' if m >= .10 else 'FAIL'))


def vias(f):
    return [(float(a), float(b)) for a, b in re.findall(r'\(via\s+\(at ([-\d.]+) ([-\d.]+)\)', open(f).read())]


tot = {k: [0, 0] for k in arms}
for k in arms:
    for f in glob.glob(d + 'lay/work/*/%s/lay.kicad_pcb' % k):
        v = vias(f); tot[k][0] += len(v)
        tot[k][1] += sum(any(j != i and math.hypot(a[0] - b[0], a[1] - b[1]) <= 2.0 for j, b in enumerate(v)) for i, a in enumerate(v))
for k in arms:
    out.append('%s vias %d, in rows (another via within 2 mm) %d' % (k, tot[k][0], tot[k][1]))
tmp = os.environ.get('TMPDIR', '/tmp')
for key in ('Aleste', 'karabas-nano', 'Control_20Board', 'srambo_1_'):
    for b in glob.glob(d + 'lay/work/*' + key + '*'):
        res = {}
        for arm in arms:
            js = tmp + '/drc349.json'
            subprocess.run(['tools/kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-error', '-o', js, b + '/' + arm + '/lay.kicad_pcb'], capture_output=True, timeout=300)
            try:
                res[arm] = collections.Counter(x['type'] for x in json.load(open(js))['violations']).get('clearance', 0)
            except Exception:
                res[arm] = 'err'
        out.append('DRC clearance ' + os.path.basename(b) + ' ' + json.dumps(res))
os.makedirs('runs/builder/e351', exist_ok=True)
open('runs/builder/e351/step1.txt', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
