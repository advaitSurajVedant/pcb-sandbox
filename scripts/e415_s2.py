import json
O = 'runs/builder/e415/'
L = {'Aleste-520EX_aleste': [('D30', 'D31'), ('D62', 'D89'), ('D30', 'X1'), ('D25', 'D70'), ('D5', 'D6'), ('D6', 'D7'), ('D7', 'D8')],
     'karabas-nano_karabas-nano-revB': [('U1', 'U2'), ('RN1', 'U2'), ('U3', 'U6'), ('U1', 'U6')]}
out = ['# E415 s2: v63 own spread over c1-c3 vs v65 test (informational)\n']
for b, ls in L.items():
    R = {c: json.load(open(O + b + '.v63' + c + '.json')) for c in ('c1', 'c2', 'c3')}
    v5 = json.load(open(O + b + '.v65.json'))
    out.append('\n## ' + b + '\n\n| run | kept mm | score | vias |\n|---|---|---|---|')
    for c, r in list(R.items()) + [('v65 test', v5)]:
        out.append('| %s | %s | %s | %s |' % (c, r['kept_mm'], r['score'], r['ours_vias']))
    k = [r['kept_mm'] for r in R.values()]
    s = [r['score'] for r in R.values()]
    v = [r['ours_vias'] for r in R.values()]
    out.append('\nv63 min %s max %s spread %.1f mm; score %s-%s; vias %s-%s; v65 minus v63 min: %.1f mm\n' % (
        min(k), max(k), max(k) - min(k), min(s), max(s), min(v), max(v), v5['kept_mm'] - min(k)))
    out.append('| bundle (sum of matching) | designer | c1 | c2 | c3 | v65 |\n|---|---|---|---|---|---|')
    for a, c in ls:
        row = []
        d = None
        for r in list(R.values()) + [v5]:
            m = [x for x in r['list'] if {x['a'], x['b']} == {a, c}]
            if not m:
                row.append('-')
                continue
            row.append(round(sum(min(x['ours_mm'], x['designer_mm']) for x in m), 1))
            d = sum(x['designer_mm'] for x in m)
        out.append('| %s->%s | %s | %s |' % (a, c, round(d, 1) if d else '-', ' | '.join(map(str, row))))
open(O + 's2.md', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
