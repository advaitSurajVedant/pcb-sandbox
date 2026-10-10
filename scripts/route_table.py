"""v3 vs v4 (--spread 2) vs --spread 3 routed table -> runs/builder/placement-v4/route_table.tsv (informational)."""
import json


def load(p):
    rows = [json.loads(x) for x in open(p)]
    return {r["board"]: r for r in rows}


def cell(r):
    return "\t".join(str(r.get(k, "-")) for k in ("T0", "T1", "T2", "T3", "wall_s"))


v3 = load("runs/builder/placement-v3/route.jsonl")
v4 = load("runs/builder/placement-v4/route.jsonl")
s3 = load("runs/builder/placement-v4-s3/route.jsonl")
out = ["board\tv3 T0 T1 T2 T3 wall\tv4s2 T0 T1 T2 T3 wall\ts3 T0 T1 T2 T3 wall"]
for b in v3:
    out.append(b + "\t" + cell(v3[b]) + "\t" + cell(v4[b]) + "\t" + (cell(s3[b]) if b in s3 else "-"))
open("runs/builder/placement-v4/route_table.tsv", "w").write("\n".join(out) + "\n")
for o in out:
    print(o.replace("\t", " ")[:150])
