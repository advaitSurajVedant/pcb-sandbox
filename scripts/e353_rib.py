"""E353: per-board ribbon log of an arm: python3 scripts/e353_rib.py ARM [board-substring]"""
import json, glob, sys
arm = sys.argv[1]
sub = sys.argv[2] if len(sys.argv) > 2 else ""
for f in sorted(glob.glob('runs/builder/e346/lay/work/*/%s/legs348.jsonl' % arm)):
    b = f.split('/')[-3]
    if sub not in b:
        continue
    L = [json.loads(l) for l in open(f) if l.strip()]
    L = [x for x in L if x.get('kind') == 'legs']
    keys = ('cand_v', 'v_wires', 'v_offset', 'v_row_ok', 'v_row_fail', 'v_leader_fail', 'v_target', 'v_frac')
    tot = {}
    for x in L:
        for k in keys:
            if k in x['rib']:
                v = x['rib'][k]
                tot.setdefault(k, []).append(v)
    print(b[:24], len(L), {k: (sum(v) if all(isinstance(i, (int, float)) for i in v) and k not in ('v_target', 'v_frac') else v[:4]) for k, v in tot.items()})
