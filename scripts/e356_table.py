"""E356 step 1 table -> runs/builder/e356/step1.txt. Walled legs of the E356 rerun (SR + diag) split by the designer path's fit."""
import json, os, sys, collections
sys.path.insert(0, 'scripts')
import e352_table_cls as T
d = 'runs/builder/e346/lay/work/'
tot = collections.defaultdict(lambda: [0, 0.0]); sf = collections.defaultdict(list)
per = {}; saved = {}
for b in sorted(os.listdir('runs/builder/e356/lay/work')):
    f = 'runs/builder/e356/lay/work/%s/SR6/legs348.jsonl' % b
    g0 = d + '%s/SR/legs348.jsonl' % b
    if not os.path.exists(f): continue
    saved[b] = sum(g['mm'] for l in open(g0) for g in json.loads(l)['legs'] if not g['ok'] and T.lcls(g['rt']) == 'walled_pads_edge') if os.path.exists(g0) else 0
    P = collections.defaultdict(lambda: [0, 0.0])
    for l in open(f):
        for g in json.loads(l)['legs']:
            if g['ok'] or T.lcls(g['rt']) != 'walled_pads_edge': continue
            x = g.get('d356')
            if not x or 'err' in x: grp = 'no_designer_leg'
            elif not x['a_ok']: grp = 'rule_mismatch'
            elif not x['b_ok']: grp = 'copper_blocks'
            else:
                grp = 'search_fault'
                sf[b].append((g['mm'], x['slack'], x['G'], x['out']))
            P[grp][0] += 1; P[grp][1] += g['mm']; tot[grp][0] += 1; tot[grp][1] += g['mm']
    per[b] = P
out = ['E356 step1 (informational): walled_pads_edge legs of SR rerun with E356_LOG, 34 lay boards. group: [legs, mm]']
out.append('pooled: ' + json.dumps({k: [v[0], round(v[1])] for k, v in tot.items()}) + ' total mm %d (saved SR walled %d)' % (sum(v[1] for v in tot.values()), sum(saved.values())))
S = [s for v in sf.values() for s in v]
if S:
    n = len(S); mm = sum(s[0] for s in S)
    out.append('search_fault: legs %d, mm %.0f; designer path leaves 12 mm window: %d legs (%.0f mm); slack beyond w/2+clr <0.1mm: %d legs, <0.25: %d, median %.3f mm; grid step G=%.3f' % (n, mm, sum(1 for s in S if s[3]), sum(s[0] for s in S if s[3]), sum(1 for s in S if s[1] < 0.1), sum(1 for s in S if s[1] < 0.25), sorted(s[1] for s in S)[n // 2], S[0][2]))
big = sorted(per, key=lambda b: -sum(v[1] for v in per[b].values()))[:8]
out.append('board: rule/copper/search/nodesigner mm | sum vs saved SR walled mm')
for b in big:
    P = per[b]; s = sum(v[1] for v in P.values())
    out.append('%s: %d/%d/%d/%d | %d vs %d (%+.1f%%)' % (b[:28], P['rule_mismatch'][1], P['copper_blocks'][1], P['search_fault'][1], P['no_designer_leg'][1], s, saved[b], 100 * (s - saved[b]) / max(saved[b], 1)))
bad = [b for b in per if saved[b] and abs(sum(v[1] for v in per[b].values()) - saved[b]) / saved[b] > .02]
out.append('boards where rerun walled mm differs >2%% from saved SR: %d of %d' % (len(bad), len(per)))
open('runs/builder/e356/step1.txt', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
