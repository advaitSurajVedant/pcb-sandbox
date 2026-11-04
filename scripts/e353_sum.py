"""E353: via-row ribbon totals per arm from the legs logs: python3 scripts/e353_sum.py RD RP"""
import json, glob, sys, collections
for arm in sys.argv[1:]:
    t = collections.Counter(); fails = collections.Counter(); boards = collections.Counter()
    for f in glob.glob('runs/builder/e346/lay/work/*/%s/legs348.jsonl' % arm):
        for l in open(f):
            j = json.loads(l)
            if j.get('kind') != 'legs':
                continue
            r = j['rib']
            for k in ('cand_v', 'v_wires', 'v_offset', 'v_row_ok', 'v_leader_fail'):
                t[k] += r.get(k, 0)
            if 'v_row_fail' in r:
                fails[r['v_row_fail'].split(':')[0]] += 1
            if r.get('v_offset'):
                boards[f.split('/')[-3][:20]] += r['v_offset']
    print(arm, dict(t), dict(fails), dict(boards))
