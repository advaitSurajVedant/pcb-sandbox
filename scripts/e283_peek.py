import json, os
d = json.load(open('data/manifests/dev-v2.json'))
dev = {i.split('__', 1)[1] for i in d['ids']}
R = [json.loads(l) for l in open('runs/builder/e212/rows.jsonl')]
bs = {r['board'] for r in R}
print(len(dev), len(bs & dev), sorted(bs & dev)[:5])
fx = [n for n in dev if os.path.exists('runs/fixtures/%s/raw.kicad_pcb' % n)]
print('fixtures', len(fx), 'splits', {r['split'] for r in R if r['board'] in dev})
