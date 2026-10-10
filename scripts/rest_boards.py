import json, os
m = json.load(open('data/manifests/place-v1.json')); ids = m['ids']
rows = [json.loads(l) for l in open('runs/builder/placement-v3/route.jsonl')]
print(list(rows[0]))
key = 'board' if 'board' in rows[0] else list(rows[0])[0]
done = {r[key] for r in rows}
rest = [i for i in ids if i not in done]
miss = [(i, f) for i in rest for f in ('v3', 'v4')
        if not os.path.exists('runs/builder/placement-%s/%s/placed.kicad_pcb' % (f, i))]
print(len(ids), len(done), len(rest), miss[:5])
os.makedirs('runs/builder/placement-rest', exist_ok=True)
json.dump(rest, open('runs/builder/placement-rest/boards.json', 'w'))
c = json.load(open('registry/runs/2026-10-10-builder-pcb-mk6-01.json'))
print({k: c[k] for k in c if 'command' in k or 'cmd' in k})
