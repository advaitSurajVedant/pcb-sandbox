import json
t = json.load(open('runs/builder/e307/table.json'))
share = {}
for k, v in t.items():
    i = v['v9']
    if not i or i['clean']:
        continue
    nz = {a: b for a, b in (i['t1'] or {}).items() if b}
    nz3 = {a: b for a, b in (i['t3'] or {}).items() if b}
    print(k[:20], 'T2=%.2f' % i['T2'], 'pc=%s' % (i['pad_conflicts'],), nz, nz3)
