import json, statistics as st

rows = json.load(open('runs/builder/e290/rows.json'))
e12 = [r for r in rows if 'e12' in r['run']]
byb = {}
for r in e12:
    byb.setdefault(r['board'], []).append(r)
n = [len(v) for v in byb.values()]
print('e12 boards', len(byb), 'trials', len(e12), 'min/med/max per board', min(n), st.median(n), max(n),
      'with pcb', sum(r['pcb'] for r in e12))
# spread of opens (value[1]) and kept-vs-best
within1 = 0
unclean = 0
out = []
for b, v in sorted(byb.items()):
    opens = [r['value'][1] for r in v]
    kept = [r['value'][1] for r in v if r['returned']]
    k = kept[0] if kept else None
    if k and k > 0:
        unclean += 1
        if k - min(opens) <= 1:
            within1 += 1
    out.append(dict(board=b, n=len(v), uniq=len({r['sha'] for r in v}), min=min(opens), med=st.median(opens),
                    max=max(opens), kept=k))
print('unclean (kept opens>0)', unclean, 'best within 1 of kept', within1)
# all runs: unique candidates (by board+sha) with value
u = {(r['board'], r['sha']) for r in rows}
print('unique board+sha all runs', len(u), 'unique with pcb', len({(r['board'], r['sha']) for r in rows if r['pcb']}))
json.dump(out, open('runs/builder/e290/s1_boards.json', 'w'))
