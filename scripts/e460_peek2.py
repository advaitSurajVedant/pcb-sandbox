import json, collections
lay = json.load(open('runs/builder/e460/lay.json'))
G = lay['groups']
for gi in (1, 5, 8):
    g = G[gi]
    print(gi, {k: (v if k != 'uw_nets' else len(v)) for k, v in g.items()})
d = json.load(open('data/trunks-v62/c82febb9497cd46e.json'))
print(d['board'], d['segments'][0])
print(lay['laid'], lay['wires'], collections.Counter(str(g.get('w_fails'))[:60] for g in G if g['laid']).most_common(6))
