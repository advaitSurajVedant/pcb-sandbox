import json, os
R = 'runs/eval/%s/place-v2-rs2/rows.jsonl'
def L(r):
    out = {}
    for l in open(R % r):
        x = json.loads(l)
        out[x['board']] = x
    return out
a = L('joint-search-v9-place-v2-rs2-e14-pin40-r1')
b = L('joint-search-v5-place-v2-rs2-e12-pin40-r1')
def clean(x):
    return bool(x['P0_ok']) and bool(x['tiers'].get('clean_pass'))
def info(x):
    t = x['tiers']
    return dict(clean=clean(x), P0=x['P0_ok'], shorts=t.get('T1_shorts'), T2=t.get('T2_legal_completion'),
                drc=t.get('T3_drc_errors'), t1=x.get('t1_kinds'), t3=x.get('t3_kinds'),
                pad_conflicts=x.get('pad_conflicts'), cons=t.get('T4_constraint_violations'))
tab = {}
for k in sorted(set(a) | set(b)):
    ia = info(a[k]) if k in a else None
    ib = info(b[k]) if k in b else None
    if (ia and ia['clean']) and (ib and ib['clean']):
        continue
    tab[k] = dict(v9=ia, v5=ib)
os.makedirs('runs/builder/e307', exist_ok=True)
json.dump(tab, open('runs/builder/e307/table.json', 'w'), indent=1, default=str)
print(len(tab), 'not clean in both; v9 clean', sum(clean(x) for x in a.values()), 'v5 clean', sum(clean(x) for x in b.values()))
for k, v in tab.items():
    f = lambda i: None if i is None else ('CLEAN' if i['clean'] else 'T2=%s sh=%s drc=%s %s %s' % (i['T2'], i['shorts'], i['drc'], i['t1'], i['t3']))
    print(k[:22], '| v9', str(f(v['v9']))[:70], '| v5', str(f(v['v5']))[:70])
