import json
for l in open('runs/builder/e524/s3/rows.jsonl'):
    r=json.loads(l)
    if r.get('arm')!='base': continue
    print(r['board'][:22],r['seed'],r.get('secs'),r.get('opens'),r.get('classes'),r.get('drc_errors'),r.get('drc_shorts'),r.get('fr1_unrouted'),r.get('fr1_wall_s'))
