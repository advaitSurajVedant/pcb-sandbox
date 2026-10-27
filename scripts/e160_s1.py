import json, glob, re, os, datetime

base = 'runs/eval/fr-keepout@v40-e13-c1/dev-v2-rs2'


def ts(s):
    return datetime.datetime.strptime(s[:23], '%Y-%m-%d %H:%M:%S.%f').timestamp()


out = {}
for d in sorted(glob.glob(base + '/*/s0')):
    b = os.path.basename(os.path.dirname(d)).split('__', 1)[-1]
    j = None
    try:
        for l in reversed(open(d + '/candidate.log').read().strip().splitlines()):
            if l.startswith('{"router"'):
                j = json.loads(l)
                break
    except Exception as e:
        out[b] = dict(err=str(e))
        continue
    if not j:
        out[b] = dict(err='no json')
        continue
    fl = d + '/fr-work/freerouting.log'
    passes = []
    t0 = None
    if os.path.exists(fl):
        for l in open(fl):
            if 'Auto-routing stage started' in l:
                t0 = ts(l)
            m = re.search(r'pass #(\d+).*\((\d+) unrouted', l)
            if m and t0:
                passes.append((round(ts(l) - t0, 1), int(m.group(2))))
    best = min(passes, key=lambda x: (x[1], x[0])) if passes else None
    cur = 10 ** 9
    lastt = 0
    gap = 0
    for t, u in passes:
        if u < cur:
            gap = max(gap, t - lastt)
            cur = u
            lastt = t
    fin = j.get('retry_final') or (j.get('reroute') or {}).get('after')
    fb = j.get('fallback') or {}
    out[b] = dict(budget=j.get('budget_s'), total=j.get('total_s'), fr_best=best, fr_gap=round(gap, 1),
                  rr_after=(j.get('reroute') or {}).get('after'), fb_start=j.get('fallback_start_s'),
                  fb_s=[x['s'] for x in fb.get('batches', [])], fb_after=fb.get('after'), final=fin)
json.dump(out, open('runs/builder/e160/s1.json', 'w'), indent=0)
for b, v in out.items():
    if v.get('final') and v['final'][1] > 0:
        print(b[:22], v['budget'], v['total'], v['fr_best'], v['fr_gap'], v['fb_start'], v['final'])
