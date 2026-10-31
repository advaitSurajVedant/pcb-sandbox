"""E283 s2: top-half coverage in mm for rankers incl. CEILING (designer's kept mm) and MODEL-MM (share x length)."""
import json, sys, io, contextlib
sys.path.insert(0, '.')
with contextlib.redirect_stdout(io.StringIO()):
    sys.path.insert(0, 'scripts')
    import e283_rank as R
B = R.B
keys = {'ceiling': lambda b: -b['sbs'], 'model_mm': lambda b: -b['model'] * b['lenrule'], 'length': lambda b: -b['lenrule'],
        'plain': lambda b: b['bk'], 'model_share': lambda b: -b['model']}


def cov(S, key):
    den = sum(b['sbs'] for b in S)
    bys = {}
    for b in S:
        bys.setdefault(b['board'], []).append(b)
    c = 0
    for bl in bys.values():
        o = sorted(bl, key=key)
        c += sum(b['sbs'] for b in o[:(len(o) + 1) // 2])
    return round(c / den, 3), round(den, 1)


out = {}
sets = {'all': B}
for tag in ('karabas', 'srambo'):
    S = [b for b in B if tag in b['board'].lower()]
    if S:
        sets[S[0]['board']] = S
for k, S in sets.items():
    out[k] = {'n': len(S), 'denominator_mm': cov(S, keys['length'])[1], **{n: cov(S, f)[0] for n, f in keys.items()}}
a = out['all']
go = a['model_mm'] >= a['length'] + 0.10
ceil = a['ceiling'] >= a['length'] + 0.10
out['verdict'] = ('GO' if go else 'STOP') + ': model_mm %.3f vs length %.3f (need +0.10); ceiling %.3f -> %s' % (
    a['model_mm'], a['length'], a['ceiling'], 'a ranker could gain >=0.10 over length' if ceil else
    'NO ranker can pass: longest half already holds that share of designer mm')
json.dump(out, open('runs/builder/e283/s2.json', 'w'), indent=1)
L = ['# E283 s2: top-half coverage of designer kept mm (once per wire)', '', '| set | n | den mm | ceiling | model_mm | length | plain | model_share |', '|---|---|---|---|---|---|---|---|']
for k, v in out.items():
    if k != 'verdict':
        L.append('| %s | %d | %s | %s | %s | %s | %s | %s |' % (k, v['n'], v['denominator_mm'], v['ceiling'], v['model_mm'], v['length'], v['plain'], v['model_share']))
L += ['', out['verdict']]
open('runs/builder/e283/s2.md', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
