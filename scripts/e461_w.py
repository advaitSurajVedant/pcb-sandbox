import json
rows = json.load(open('runs/builder/e461/rows.json'))
w = {}
for r in rows:
    w[r['tag']] = w.get(r['tag'], 0) + max(r['des'] - r['fin'], 0)
S = sum(w.values())
print('pair-level (autopsy 5806):', {k: [round(v), round(100 * v / S)] for k, v in w.items()}, round(S))
# plan vs final on both pairs, laid apart: fin < des
b = [r for r in rows if r['tag'] == 'both']
print('both pairs', len(b), 'plan sum', sum(r['plan'] for r in b), 'fin sum', round(sum(r['fin'] for r in b)), 'des sum', round(sum(r['des'] for r in b)))
chain = [r for r in b if r['des'] == 574.7]
print('RAM chain pairs', len(chain), 'gap', round(sum(r['des'] - r['fin'] for r in chain)))
