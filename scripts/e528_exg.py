import json
for s in (0, 1, 2):
    p = 'runs/builder/e524/s3/work/s%d-base-OpenHardwareExG_Shield_OpenHardwareExG_Shield/log.txt' % s
    d = json.loads(open(p).read().splitlines()[-1])
    print('seed', s, [(k, d.get(k)) for k in ('budget_s', 'freerouting_cap_s', 'job_timeout_s', 'freerouting_exit', 'fr_final')])
    for k in ('legalize', 'starved', 'dangling'):
        if k in d:
            print(' ', k, json.dumps(d[k])[:200])
    rr = d.get('reroute')
    if rr:
        print('  reroute', json.dumps([(k, v) for k, v in rr.items() if k != 'rounds'])[:200])
        for x in rr.get('rounds', []):
            print('   ', json.dumps(x)[:230])
    print('  keys', [k for k in d if k not in ('minima', 'board_rules')][-25:])
