"""E417: write data/e417_cut.json: blocker runs of E416 as geometry descriptors (net, layer, segs) from the plan E398 indexed (data/trunks)."""
import json, sys
sys.path.insert(0, '.')
from router.fr_keepout import trunk_cut as T
S = json.load(open('runs/builder/e416/s1.json'))
PL = {'Aleste-520EX_aleste': '1efb10c525127ea8', 'karabas-nano_karabas-nano-revB': 'c82febb9497cd46e'}
out = {}
for b, k in PL.items():
    runs = T.runs_of(json.load(open('data/trunks/%s.json' % k))['segments'])
    ids = [r['idx'] for r in S[b]['rows'] if r['blocker']]
    out[k] = {'board': b, 'runs': [{'old_idx': i, 'net': runs[i]['net'], 'layer': runs[i]['layer'],
              'segs': [[list(a), list(c)] for a, c in runs[i]['segs']]} for i in ids]}
json.dump(out, open('data/e417_cut.json', 'w'))
print({k: len(v['runs']) for k, v in out.items()})
