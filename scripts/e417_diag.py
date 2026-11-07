"""E417 diag: why Aleste listed runs do not match the v62 plan."""
import json, sys
sys.path.insert(0, '.')
from router.fr_keepout import trunk_cut as T
k = '1efb10c525127ea8'
cfg = json.load(open('data/e417_cut.json'))[k]
p1 = json.load(open('data/trunks/%s.json' % k)); p2 = json.load(open('data/trunks-v62/%s.json' % k))
print({x: p2.get(x) for x in p2 if x != 'segments' and x != 'vias'} if len(str(p2)) < 0 else [x for x in p2])
print(len(p1['segments']), len(p2['segments']))
r2 = T.runs_of(p2['segments'])
for e in cfg['runs'][:3]:
    print(e['net'], e['layer'], e['segs'][:2])
    c = [r for r in r2 if r['net'] == e['net']]
    print('  v62 same net:', [(r['layer'], [list(s) for s in r['segs'][:2]]) for r in c][:3])
