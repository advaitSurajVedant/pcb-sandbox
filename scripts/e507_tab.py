import json
o = json.load(open('runs/builder/e507/all.json'))
L = ['| board | opens E450/v63 | score E450 | score v63 | kept_mm E450/v63 | designer_mm | vias grouped E450/v63 | via opens inter/intra E450 | v63 |', '|---|---|---|---|---|---|---|---|---|']
tv = {'e450': [0, 0], 'v63': [0, 0]}
for b, r in o.items():
    e, v = r['e450'], r['v63']
    be, bv = e['bundle'], v['bundle']
    def vs(x):
        s = x['split'].get('via', {})
        return s.get('inter', 0), s.get('intra', 0) + s.get('none', 0)
    for t, x in (('e450', e), ('v63', v)):
        i, j = vs(x)
        tv[t][0] += i
        tv[t][1] += j
    L.append('| %s | %s/%s | %s | %s | %s/%s | %s | %s/%s | %s | %s |' % (
        b[8:34], e['opens'], v['opens'], be.get('score'), bv.get('score'), be.get('kept_mm'), bv.get('kept_mm'),
        be.get('designer_mm'), be.get('ours_vias_grouped'), bv.get('ours_vias_grouped'), vs(e), vs(v)))
L.append('via opens (inter, other) totals: %s' % tv)
open('runs/builder/e507/table.md', 'w').write('\n'.join(L))
print('\n'.join(L))
