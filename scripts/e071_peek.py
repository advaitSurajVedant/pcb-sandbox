import json
R = 'runs/eval/joint-search-v5-place-v2-rs2-e11-pin37-r1/place-v2-rs2/'
r = json.loads(open(R + 'rows.jsonl').readline())
print(json.dumps({k: v for k, v in r.items() if k not in ('placer', 'p0', 'inner_router')})[:1800])
print(open(R + 'bobc_matrix_clock/router.log').read()[:500])
