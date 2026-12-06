import json, os
R = 'runs/'
ours = {r['board']: r['opens'] for r in json.load(open(R + 'e580/causes.json'))}
des = {}
for l in open(R + 'e581/designer_causes.md'):
    c = [x.strip() for x in l.split('|')[1:-1]]
    if len(c) > 2 and c[1].isdigit() and c[0] != 'TOTAL':
        des[c[0]] = int(c[1])
p0 = json.load(open(R + 'e584/p0_kinds.json'))
rows = []
for b in ours:
    d = des.get(b, 0)
    k = p0.get(b, {}).get('counts', {})
    rows.append((b, ours[b], d, ours[b] - d, bool(k), k.get('real-real', 0)))
tf = sum(r[3] for r in rows if r[4])
tp = sum(r[3] for r in rows if not r[4])
nf = sum(1 for r in rows if r[4])
npass = len(rows) - nf
out = ['| board | ours | designer | gap | P0 | real-real |', '|---|---|---|---|---|---|']
for r in rows:
    out.append('| %s | %d | %d | %d | %s | %d |' % (r[0][:34], r[1], r[2], r[3], 'FAIL' if r[4] else 'pass', r[5]))
S = sum(r[3] for r in rows)
out.append('| TOTAL | %d | %d | %d | | |' % (sum(r[1] for r in rows), sum(r[2] for r in rows), S))
fpb = tf / max(nf, 1)
ppb = tp / max(npass, 1)
out.append('fail boards %d: gap %d (%.0f%%), %.1f/board; pass boards %d: gap %d (%.0f%%), %.1f/board' % (nf, tf, 100 * tf / S, fpb, npass, tp, 100 * tp / S, ppb))
os.makedirs(R + 'e585', exist_ok=True)
open(R + 'e585/table.md', 'w').write('\n'.join(out))
print('\n'.join(out[-3:]))
