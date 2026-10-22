import json,glob,re
for d in ['h1','h2','h3','c4']:
    for f in glob.glob(f'runs/builder/fr-keepout-v42/r3/{d}/*/row.json'):
        r=json.load(open(f)); print(d,{k:(v if not isinstance(v,(list,dict)) else str(v)[:120]) for k,v in r.items()})
    for l in glob.glob(f'runs/builder/fr-keepout-v42/r3/{d}/*/run.log'):
        for ln in open(l):
            if re.search('dangling-guard|retry_final|dangling-clean',ln): print('  ',ln.strip()[:200])
