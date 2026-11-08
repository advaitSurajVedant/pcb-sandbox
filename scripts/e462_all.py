import json, pathlib, glob, importlib.util
sp = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py'); a = importlib.util.module_from_spec(sp); sp.loader.exec_module(a)
AD = pathlib.Path('runs/autopsy/fr-keepout@v64-e14-c3/dev-v2-rs2')
RD = pathlib.Path('runs/eval/fr-keepout@v64-e14-c3/dev-v2-rs2')
plans = {}
for f in glob.glob('data/trunks-v62/*.json'):
    d = json.load(open(f)); plans[d['board']] = {s['net'] for s in d['segments']}
out = {}; lines = []
for f in sorted(AD.glob('pcbench__*.json')):
    key = f.stem
    rep = (json.load(open(f)).get('via_plan') or {}).get('bundle_report') or {}
    L = rep.get('list') or []
    if not L: continue
    pl = None
    for k, v in plans.items():
        if k.endswith(key.replace('pcbench__', '')) or key.endswith(k): pl = v
    old = sum(r['designer_mm'] - r['ours_mm'] for r in L)
    # count each net once: assign net to the row where designer keeps most; row keeps only unclaimed nets' share
    seen = {}; rows = []
    for r in sorted(L, key=lambda r: -r['designer_mm']):
        ns = tuple(sorted(r['nets']))
        if ns in seen: continue
        seen[ns] = 1
        k = sum(n in pl for n in ns) if pl is not None else 0
        tag = 'noplan' if pl is None else 'both' if k == len(ns) else 'none' if k == 0 else 'one'
        rows.append(dict(a=r['a'], b=r['b'], n=len(ns), tag=tag, des=r['designer_mm'], fin=r['ours_mm'], g=max(r['designer_mm'] - r['ours_mm'], 0)))
    once = sum(x['g'] for x in rows)
    sh = {}
    for x in rows: sh[x['tag']] = sh.get(x['tag'], 0) + x['g']
    out[key] = dict(old=round(old), once=round(once), pairs=len(L), sets=len(rows), share={k: round(v) for k, v in sh.items()}, top=sorted(rows, key=lambda x: -x['g'])[:6])
json.dump(out, open('runs/builder/e462/table.json', 'w'), indent=1)
tab = sorted(out.items(), key=lambda kv: -kv[1]['once'])
print('suite old', sum(v['old'] for v in out.values()), 'once', sum(v['once'] for v in out.values()))
for k, v in tab[:12]: print(k[-28:], v['old'], v['once'], v['pairs'], v['sets'], v['share'])
