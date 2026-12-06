import json
r = json.loads(open("runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2/rows.jsonl").readline())
d = r["tiers"]["detail"]
print({k: (v if not isinstance(v, (dict, list)) else "..") for k, v in d.items()})
print(r["router"], r["tiers"]["T5_vias"])
