import json,glob,collections
d=collections.defaultdict(list)
for r in (1,2,3):
    for f in glob.glob(f'runs/eval/fr-keepout@v34-e9-r{r}/dev-v2-rs/summary.json')+glob.glob(f'runs/eval/fr-keepout@v34-e9-r{r}/*/summary.json'):
        for row in json.load(open(f))['rows']:
            t=row['tiers'];rj=t['detail'].get('required_joins') or {}
            d[row['board']].append((rj.get('suite_nets',0)-rj.get('made',0),bool(t.get('clean_pass'))))
for b,v in sorted(d.items()):
    if any(0<o<=5 for o,c in v): print(b[9:45],v)
