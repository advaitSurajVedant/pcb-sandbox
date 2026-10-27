import json, glob, collections
f = glob.glob('runs/autopsy/fr-keepout@v40-e13-c1/*/pcbench__P8000*.json')[0]
a = json.load(open(f))
h = json.load(open('runs/builder/e170/holes.json'))
ho = {n for d in h['hole_clearance'].values() for n in d['nets']}
oth = {n for v in h['other_nets'].values() for n in v}
L = a['list']
print(a['opens'], len(L), dict(collections.Counter(c['class'] for c in L)))
print('open nets', sorted({c['net'] for c in L}))
print('hole nets', sorted(ho))
print('edge/court/mask nets', sorted(oth))
r = {'opens': a['opens'], 'listed': len(L), 'on_hole_nets': sum(c['net'] in ho for c in L),
     'on_hole_edge_court_nets': sum(c['net'] in (ho | oth) for c in L)}
print(r)
h['opens_vs_errors'] = r
json.dump(h, open('runs/builder/e170/holes.json', 'w'), indent=1)
