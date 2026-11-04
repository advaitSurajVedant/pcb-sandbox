import json, glob
for f in sorted(glob.glob('runs/builder/e346/lay/work/*/SR/legs348.jsonl')):
    b = f.split('/')[-3]
    if not any(x in b for x in ('Aleste', 'karabas', 'Control_20', 'srambo_1')):
        continue
    L = [json.loads(l) for l in open(f) if l.strip()]
    L = [x for x in L if x.get('kind') == 'legs']
    r = L[-1]['rib']
    print(b[:22], len(L), json.dumps({k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.items()}))
