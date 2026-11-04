import json, sys
d = 'runs/builder/e346/'
def load(f):
    return {r['board']: r for r in map(json.loads, open(f)) if r.get('board')}
A = load('runs/builder/e350/rows_SP_before.jsonl'); B = load(d + 'rows_SF.jsonl')
secs = {}
for l in open(d + 'lay/rows.jsonl'):
    r = json.loads(l)
    if r.get('arm') in ('SP', 'SF'):
        secs.setdefault(r['arm'], {})[r['board']] = r.get('secs', 0)
common = sorted(set(A) & set(B))
def stat(ks):
    des = sum(A[k]['des'] for k in ks)
    pa = sum(A[k]['kept'] for k in ks) / des; pb = sum(B[k]['kept'] for k in ks) / des
    ma = sum(A[k]['kept'] / A[k]['des'] for k in ks if A[k]['des']) / len(ks); mb = sum(B[k]['kept'] / B[k]['des'] for k in ks if B[k]['des']) / len(ks)
    return 'n=%d pooled %.3f -> %.3f  mean %.3f -> %.3f' % (len(ks), pa, pb, ma, mb)
print('same boards:', stat(common))
print('without d20_tri_r1.0:', stat([k for k in common if 'd20_tri_r1.0' not in k]))
print('all SF boards pooled/mean:', 'pooled %.3f' % (sum(B[k]['kept'] for k in B) / sum(B[k]['des'] for k in B)))
ss = secs['SP']; sf = secs['SF']
ks = [k for k in common if k in ss and k in sf]
print('lay secs total SP %.0f SF %.0f ratio %.2f; max SF %.0f' % (sum(ss[k] for k in ks), sum(sf[k] for k in ks), sum(sf[k] for k in ks) / max(1, sum(ss[k] for k in ks)), max(sf.values())))
print('SF missing from before:', sorted(set(B) - set(A)))
