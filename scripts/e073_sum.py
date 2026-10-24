import glob
import json

R = []
for f in sorted(glob.glob('runs/builder/e073/move_r1_shard*.json')):
    R += json.load(open(f))
json.dump(R, open('runs/builder/e073/move_r1.json', 'w'), indent=1)
for r in R:
    m = r.get('move')
    m = m if isinstance(m, dict) else {'err': str(m)[-60:]}
    a = r.get('after', {})
    print(r['board'][:20], r.get('before', {}).get('left'), a.get('left'), m.get('tried'), m.get('kept'),
          m.get('fin_kept'), a.get('shorts'), a.get('drc'), m.get('err'), r.get('s'))
