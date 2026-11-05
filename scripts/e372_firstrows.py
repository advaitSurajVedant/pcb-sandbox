import json, collections
R = [json.loads(l) for l in open('runs/builder/e372/rows.jsonl')]
B = collections.defaultdict(list)
for r in R:
    B[r['board']].append(r)
nz = [b for b, v in B.items() if any(x['kept'] > 0 for x in v)]
d0 = [b for b, v in B.items() if all(x.get('run', 0) == 0 for x in v)]
st = collections.Counter(json.loads(l).get('status') for l in open('runs/builder/e372/boards.jsonl'))
print(json.dumps(dict(rows=len(R), boards=len(B), nonzero_kept_boards=len(nz), zero_run_boards=d0,
                      status=dict(st), vars=sorted({r['var'] for r in R}))))
