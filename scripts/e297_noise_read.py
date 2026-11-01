import json, collections, statistics as st
e292 = collections.defaultdict(dict)
for l in open('runs/builder/e292/full/rows.jsonl'):
    r = json.loads(l)
    if r.get('status') == 'ok' and r.get('opens') is not None:
        e292[r['board']][r['i']] = r['opens']
d = collections.defaultdict(lambda: collections.defaultdict(list))
for l in open('runs/builder/e297/noise/rows.jsonl'):
    r = json.loads(l)
    if r.get('status') != 'ok' or r['kind'] not in ('model', 'wl', 'best'):
        continue
    d[r['board']][(r['kind'], r['i'])].append((r['rep'], r['opens']))
out = ['board | e292mean | model | wl | best (mean of reps; n) | spread']
sm = sw = 0; mw = mb = 0; sp = []; nb = 0
for b in sorted(d):
    em = st.mean(e292[b].values())
    m = {}; sps = []
    for (k, i), v in d[b].items():
        v = [o for _, o in sorted(v)[-3:]]
        m[k] = (st.mean(v), len(v))
        if len(v) > 1: sps.append(max(v) - min(v))
    if sps: sp.append(st.mean(sps)); nb += 1
    g = lambda k: m.get(k, (float('nan'), 0))
    out.append('%s | %.1f | %.1f(%d) | %.1f(%d) | %.1f(%d)' % (b[:18], em, *g('model'), *g('wl'), *g('best')))
    if 'model' in m and 'wl' in m:
        sm += m['model'][0]; sw += m['wl'][0]; mw += m['model'][0] < m['wl'][0]
    if 'best' in m: mb += m['best'][0] <= em + 1
out.append('model sum %.1f wl sum %.1f; model<wl %d/8; model<E292 mean n/a here; best<=E292mean+1 %d/8' % (sm, sw, mw, mb))
out.append('same-layout spread mean %.2f over %d boards with repeats; gap/board %.1f' % (st.mean(sp) if sp else 0, nb, (sw - sm) / 8))
print('\n'.join(out))
