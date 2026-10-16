import json
o = json.load(open('runs/builder/fr-keepout-v36/all.json'))
for x in o:
    if x['pads'] > 250:
        c = sum(r['clean'] for r in x['rows'])
        print(x['board'][9:36], x['pads'], c, [(r['open'], sum(r['err'].values()), round(r['rt'])) for r in x['rows']],
              sorted(set(k for r in x['rows'] for k in r['err'])))
