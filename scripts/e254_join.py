import json, math, collections
b = json.load(open('runs/builder/e254/bundles_v40.json'))['list']
o = json.load(open('runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json'))['list']


def near(p, q):
    return math.dist(p, q) < 0.6


per = collections.defaultdict(lambda: {'open': 0, 'causes': collections.Counter()})
hit = 0
for r in o:
    f = False
    k = None
    for i, x in enumerate(b):
        for j in range(len(x['nets'])):
            if x['nets'][j] != r['net']:
                continue
            A, B = x['ends_a'][j], x['ends_b'][j]
            if (near(r['a'], A) and near(r['b'], B)) or (near(r['a'], B) and near(r['b'], A)):
                f = True
                k = i
                break
        if f:
            break
    if f:
        hit += 1
        per[k]['open'] += 1
        per[k]['causes'][r['class']] += 1
tot = collections.Counter(r['class'] for r in o)
lines = ['# E254 step 1, part A (informational)', '',
         'Opens on Aleste (v40 e14-c2): %d; in a bundle: %d. All causes: %s' % (len(o), hit, dict(tot)), '',
         'Match: open list pin ends vs bundle pin ends, 0.6 mm, same net.', '',
         '| bundle | wires | open | causes | order | ours mm | vias (in rows) |', '|---|---|---|---|---|---|---|']
for k, p in sorted(per.items(), key=lambda kv: -kv[1]['open']):
    x = b[k]
    lines.append('| %s->%s | %d | %d | %s | %s | %s | %d (%d) |' % (
        x['a'], x['b'], x['wires'], p['open'], dict(p['causes']), x['order'], x['ours_mm'], x['ours_vias'], x['ours_vias_grouped']))
open('runs/builder/e254/step1.md', 'w').write('\n'.join(lines) + '\n')
print(len(o), hit, len(per), dict(tot))
