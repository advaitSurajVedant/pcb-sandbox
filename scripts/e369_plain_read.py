import json, collections
R = collections.defaultdict(dict)
for l in open('runs/builder/e369/plain/rows34.jsonl'):
    r = json.loads(l); R[r['board']][r['arm']] = r
ok = []; miss = []; tf = []
for b, a in sorted(R.items()):
    v, o = a.get('V0'), a.get('BO8')
    if not v or not o or v['status'] != 'ok' or o['status'] != 'ok':
        miss.append((b, v and v['status'], o and o['status'])); continue
    d = v['designer_mm']
    if not d: continue
    ok.append((b, v['kept_mm'], o['kept_mm'], d))
    vs = v['secs']; mx = max(o['var_secs']) if o.get('var_secs') else o['secs']
    if mx > max(2 * vs, vs + 300): tf.append((b, round(vs), round(mx)))
sv = sum(x[1] for x in ok); so = sum(x[2] for x in ok); sd = sum(x[3] for x in ok)
print('n', len(ok), 'boards', len(R), 'V0', round(sv / sd, 4), 'BO8', round(so / sd, 4), 'diff', round((so - sv) / sd, 4))
print('missing', miss); print('timefail', tf)
for b in R:
    if b.startswith('Aleste'):
        print({k: (x['status'], x['secs'], x.get('var_secs') and max(x['var_secs'])) for k, x in R[b].items()})
print('worse', [(b, v, o) for b, v, o, d in ok if o < v - 1])
