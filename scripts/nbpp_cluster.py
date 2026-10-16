import json, re, os
base = 'runs/eval/fr-keepout@v34-e9-r%d/dev-v2-rs/'
runs = []
for i in (1, 2, 3):
    d = {}
    for l in open(base % i + 'results.jsonl'):
        x = json.loads(l)
        d[x['board']] = x
    runs.append(d)
out = []
for b in runs[0]:
    p = base % 1 + b + '/s0/input.kicad_pcb'
    n = len(re.findall(r'^\s*\(pad ', open(p).read(), re.M)) if os.path.exists(p) else -1
    rows = []
    for r in runs:
        x = r[b]
        t = x['tiers']
        dt = t['detail']
        rj = dt['required_joins']
        rows.append(dict(clean=bool(t['clean_pass']), open=rj['suite_nets'] - rj['made'],
                         err=dict(dt.get('counted_types') or {}), sh=t['T1_shorts'], rt=x['runtime_s']))
    out.append(dict(board=b, pads=n, rows=rows))
json.dump(out, open('runs/builder/fr-keepout-v36/all.json', 'w'))
