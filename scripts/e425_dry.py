"""E425 s1 dry run: name blocker runs from v63 c1..c3 stored autopsies; compare with E416's list (data/e417_cut.json).
Writes runs/builder/e425/s1.md and s1.json."""
import json, os, sys
sys.path.insert(0, '.')
from router import e425_two_pass as P
from router.fr_keepout import trunk_cut as T

cut = json.load(open('data/e417_cut.json'))
BO = {'pcbench__Aleste-520EX_aleste': '1efb10c525127ea8', 'pcbench__karabas-nano_karabas-nano-revB': 'c82febb9497cd46e'}
md = ['# E425 s1: blocker naming dry run (informational)\n',
      'Rule: per wires-class open, each blocker net with a stored trunk run -> its run nearest the open line (any distance), as E416. '
      'Covered = E416 listed run matched (net+layer+endpoints) by a named run. Router: router/e425_two_pass.py. No Freerouting run.\n',
      '| board | run | opens | named runs | of total runs | E416 covered | extra named (not in E416) | named mm |', '|-|-|-|-|-|-|-|-|']
res = {}
for b, key in BO.items():
    plan = json.load(open('data/trunks/%s.json' % key))
    runs = T.runs_of(plan['segments'])
    listed = cut[key]['runs']
    for c in ('c1', 'c2', 'c3'):
        d = json.load(open('runs/autopsy/fr-keepout@v63-e14-%s/dev-v2-rs2/%s.json' % (c, b)))
        hit = P.name_blockers(d['list'], runs)
        lm = T.match_runs(runs, listed)
        cov = len(set(hit) & set(lm))
        mm = sum(runs[i]['len'] for i in hit)
        md.append('| %s | %s | %d | %d | %d | %d of %d | %d | %.0f |' % (b[9:24], c, len(d['list']), len(hit), len(runs), cov, len(listed), len(hit) - cov, mm))
        res.setdefault(b, {})[c] = dict(opens=len(d['list']), named=len(hit), covered=cov, listed=len(listed), extra=len(hit) - cov, mm=round(mm, 1))
a, k = res['pcbench__Aleste-520EX_aleste']['c2'], res['pcbench__karabas-nano_karabas-nano-revB']['c2']
md.append('\nGO line (run 2): Aleste %d of 6 (need 4), karabas %d of 7 (need 5): %s' % (a['covered'], k['covered'], 'GO' if a['covered'] >= 4 and k['covered'] >= 5 else 'NO GO'))
os.makedirs('runs/builder/e425', exist_ok=True)
open('runs/builder/e425/s1.md', 'w').write('\n'.join(md) + '\n')
json.dump(res, open('runs/builder/e425/s1.json', 'w'))
print('\n'.join(md[4:]))
