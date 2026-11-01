import sys, json
sys.path.insert(0, 'scripts'); sys.path.insert(0, '.')
import e297_s1 as s
from router.search import learned_pick as lp
by = s.load()
b = sorted(by)[0]; r = by[b][0]
p = '%s%s/%d/placed.kicad_pcb' % (s.ROOT, b, r['i'])
print(max(abs(a - c) for a, c in zip(lp.features(p), r['f'])))
