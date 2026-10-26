import json, glob, os, collections
R = 'runs/builder/e101/e110/'
out = []
freed = {}
tried = {}
for f in sorted(glob.glob(R + '*.events.json')):
    b = os.path.basename(f).split('.')[0]
    ev = json.load(open(f))
    freed[b] = len({e['net'] for e in ev if e.get('kept')})
    tried[b] = len({e['net'] for e in ev})
    for e in ev:
        for x in e.get('dump', []):
            if not x['kept']:
                out.append(dict(board=b, **x))
os.makedirs('runs/builder/e110', exist_ok=True)
json.dump(out, open('runs/builder/e110/rejects.json', 'w'), indent=1)
c = collections.Counter((x['where'], x['laid_by_move'], x['via_laid_by_move'], x['short'] < x['cell'] / 2) for x in out)
print(json.dumps(dict(n=len(out), freed=freed, nets_tried=tried, by=[[list(k), v] for k, v in c.items()],
                      max_short=max([x['short'] for x in out], default=0),
                      cell=sorted({round(x['cell'], 3) for x in out}))))
# new offenders only: drop (board, track seg, via) keys seen in 3+ tries (pre-existing violations)
kc = collections.Counter()
for f in sorted(glob.glob(R + '*.events.json')):
    b = os.path.basename(f).split('.')[0]
    for e in json.load(open(f)):
        for x in e.get('dump', []):
            kc[(b, json.dumps(x['seg']), json.dumps(x['via_xy']))] += 1
new = [x for x in out if kc[(x['board'], json.dumps(x['seg']), json.dumps(x['via_xy']))] <= 2]
json.dump(new, open('runs/builder/e110/rejects_new.json', 'w'), indent=1)
c2 = collections.Counter((x['board'], x['where'], 'laid' if x['laid_by_move'] else 'moved', 'viaNew' if x['via_laid_by_move'] else 'viaOld', x['short'] < x['cell'] / 2) for x in new)
print(len(new), json.dumps([[list(k), v] for k, v in c2.items()]))
print(json.dumps([[round(x['short'], 3), round(x['cell'], 3), round(x['seglen'], 2)] for x in new][:12]))
