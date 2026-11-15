import json
t = json.load(open('runs/builder/e546/table2.json'))
for r in t['rows']:
    if r['run'] != 1:
        continue
    for i, st in enumerate(r['stations']):
        ab = [k for k, v in (st.get('ours_only_away_mm') or {}).items() if v == 'absent']
        print(r['net'], i, st['label'], st.get('ours_only'), 'absent', ab)
