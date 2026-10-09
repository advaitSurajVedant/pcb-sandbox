import glob, json, pathlib
for f in sorted(glob.glob('runs/builder/harvest-rules/*.json')):
    d = json.load(open(f))
    for k in ('refill', 'norefill'):
        v = d[k]
        print(d['id'][:42], k, v['rules_source'], v['T2'] and round(v['T2'], 3), v['T3'], v['accepted'])
for ln in open('data/manifest.jsonl'):
    r = json.loads(ln)
    if r['family'].startswith('github:'):
        d = pathlib.Path('data/boards') / r['id']
        print(r['id'][:55], 'orig' if (d / 'input.kicad_pro').exists() else 'none')
