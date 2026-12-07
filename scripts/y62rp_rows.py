import json
p = "runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2/rows.jsonl"
r = [json.loads(l) for l in open(p)]
print(len(r))
x = r[0]
for k, v in x.items():
    if k != "inner_router":
        print(k, str(v)[:200])
