import json, os

base = 'runs/builder/fr-keepout-v43/fast'
os.makedirs(base + '/specs', exist_ok=True)
rows = []
for i in (1, 2, 3):
    path = 'runs/eval/fr-keepout@v40-e11-r%d/dev-v2-rs2/results.jsonl' % i
    rows.append({r['board']: r for r in map(json.loads, open(path))})
clean = [b for b in rows[0] if all(b in r and r[b]['tiers'].get('clean_pass') for r in rows)]
hort = [b for b in rows[0] if 'Horticulture' in b]
mppt = [b for b in rows[0] if 'mppt-2420-hc' in b]
rt = sorted(clean, key=lambda b: -max(r[b]['runtime_s'] for r in rows))
ctrl = [b for b in rt if b not in hort + mppt]
top2 = ctrl[:2]
rest = ctrl[2:]
others = rest[::max(1, len(rest) // 3)][:3]
sel = top2 + others
print(len(clean), hort, mppt, sel)
spec = json.load(open('runs/referee/pcb-16b5/specs/fr-keepout-v40-e11-r1.json'))
plan = dict(name='builder-v43-fast', release_commit='88a24b80f97a35d988458a1a0e60b5c905590e56',
            worktree='runs/wt/builder-v43-fast', cpus=list(range(8)) + list(range(16, 24)),
            record=base + '/record.json', runs=[])
for n in (1, 2, 3):
    s = dict(spec)
    s['id'] = 'builder-v43fast-r%d' % n
    s['command'] = spec['command'] + ['--post-retries', '2']
    s['note'] = 'informational builder fast loop (pcb-oz62 part 3)'
    s['version'] = '43-fast'
    p = '%s/specs/builder-v43fast-r%d.json' % (base, n)
    json.dump(s, open(p, 'w'), indent=1)
    plan['runs'].append(dict(spec=p, suite='dev-v2-rs2', router_commit='8db20304',
                             boards=hort + mppt + (sel if n == 1 else [])))
json.dump(plan, open(base + '/plan.json', 'w'), indent=1)
