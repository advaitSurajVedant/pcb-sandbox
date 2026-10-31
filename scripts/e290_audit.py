import json, glob, os, statistics as st

rows = []
for log in glob.glob('runs/eval/joint-search*/*/*/place/placer.log'):
    p = log.split('/')
    run, board = p[2], p[4]
    try:
        d = json.loads(open(log).read().strip().splitlines()[-1])
    except Exception:
        continue
    root = os.path.dirname(log)
    for t in d.get('trials', []):
        v = t.get('value')
        if v is None:
            continue
        pcb = os.path.exists(root + '/placed.ps-work/' + t['setting'] + '/placed.kicad_pcb')
        rows.append(dict(run=run, board=board, setting=t['setting'], sha=t['sha256'], value=v,
                         returned=(t['setting'] == d.get('returned')), pcb=pcb))
os.makedirs('runs/builder/e290', exist_ok=True)
json.dump(rows, open('runs/builder/e290/rows.json', 'w'))
byb = {}
for r in rows:
    byb.setdefault((r['run'], r['board']), []).append(r)
print(len({r['run'] for r in rows}), 'runs', len(byb), 'run-boards', len(rows), 'trials', sum(r['pcb'] for r in rows), 'with pcb')
print('uniq sha', len({r['sha'] for r in rows}))
print('trials/board median', st.median(len(v) for v in byb.values()))
print(rows[0])
