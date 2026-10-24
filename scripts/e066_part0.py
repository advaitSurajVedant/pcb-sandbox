import json, collections
rows = collections.defaultdict(list)
for r in (1, 2, 3):
    for l in open(f'runs/eval/fr-keepout@v40-e11-r{r}/dev-v2-rs2/results.jsonl'):
        x = json.loads(l); x['run'] = r; rows[x['board']].append(x)
out = []
for b, v in rows.items():
    if all(y['tiers'].get('clean_pass') for y in v):
        continue
    for y in v:
        t = y['tiers']; ci = y.get('candidate_info') or {}
        cap = ci.get('budget_s') or 560.0
        out.append(dict(board=b[9:], run=y['run'], clean=t.get('clean_pass'), runtime=y['runtime_s'],
                        cap=cap, left=round(cap - y['runtime_s'], 1),
                        detail=t.get('detail'), T3=t.get('T3_drc_errors'), T1=t.get('T1_shorts'),
                        T2=round(t.get('T2_legal_completion') or 0, 4),
                        rr_after=(ci.get('reroute') or {}).get('after'),
                        fr_unrouted=(ci.get('fr_final') or {}).get('unrouted'), routed=t.get('routed')))
json.dump(out, open('runs/builder/e066/part0_raw.json', 'w'), indent=0)
for o in out:
    if o['run'] == 1:
        print(o['board'][:30], o['clean'], o['runtime'], o['left'], o['T2'], o['T3'], o['rr_after'])
print(list((out[0]['detail'] or {})))
