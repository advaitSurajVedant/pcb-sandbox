import json, collections
R = json.load(open('runs/builder/e531/twins.json'))
for e in R['pcbench__kitspace_120-channel-test-board']:
    print(e['net'], e['cls'], e['twins'], e['clean_twins'], e['m2'], e['twin'], e['delta'], e['clash'])
why = collections.Counter()
for b, r in R.items():
    for e in r:
        if e['m1'] != 'TWIN':
            why[(b[8:22], e['m1'], e.get('why', 'sig:%s' % e.get('twins')))] += 1
for k, v in sorted(why.items()):
    print(k, v)
