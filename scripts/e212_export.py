"""E212 step 3: export the 3 MLPs to numpy (trunk.py runs in system python without torch) + the two rules' tables."""
import json, numpy as np, torch
d = {}
for s in range(3):
    sd = torch.load('runs/builder/e212/model/mlp_s%d.pt' % s)
    for k, i in (('0', 'W0'), ('3', 'W1'), ('5', 'W2')):
        d['%s_%d' % (i, s)] = sd[k + '.weight'].numpy(); d['b%s_%d' % (i[1], s)] = sd[k + '.bias'].numpy()
n = np.load('runs/builder/e212/model/norm.npz'); d['mu'] = n['mu']; d['sd'] = n['sd']
np.savez('runs/builder/e212/model/mlp_np.npz', **d)
R = [json.loads(l) for l in open('runs/builder/e212/rows.jsonl')]
R = [r for r in R if r['share'] is not None and r['split'] == 'train']
kd = {}
for r in R:
    kd.setdefault(r['order'] + ('+2row' if r['two_row'] else ''), []).append((r['share'], r['changes_layer']))
t = {k: [float(np.mean([a for a, b in v])), float(np.mean([b for a, b in v]))] for k, v in kd.items()}
t['_all'] = [float(np.mean([r['share'] for r in R])), float(np.mean([r['changes_layer'] for r in R]))]
json.dump(t, open('runs/builder/e212/model/rules.json', 'w'), indent=1); print(t)
