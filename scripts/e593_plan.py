"""E593: mark NO VOTE boards (route=false) in runs/e593/plan.json, write notes table, print budgets."""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]
p = R / "runs/e593/plan.json"
r = json.load(open(p))
nv = {}
for k, b in r["boards"].items():
    name = next(x["board"] for x in r["layouts"] if x["board"] and k)  # placeholder, replaced below
names = {}
for x in r["layouts"]:
    names.setdefault(x["board"], x)
keys = list(r["boards"])
bl = list(dict.fromkeys(x["board"] for x in r["layouts"]))
for k, bn in zip(keys, bl):
    b = r["boards"][k]
    novote = len(b["big"]) == 0 or b["n_differ"] == 0 or any(
        not x["p0"] for x in r["layouts"] if x["board"] == bn and x["arm"] == "PIN-DES")
    b["novote"] = novote
    for x in r["layouts"]:
        if x["board"] == bn and novote:
            x["route"] = False
V = R / "runs/eval/joint-search-v10-place-v2-rs2-e14-pin74-r1/place-v2-rs2/rows.jsonl"
bud = {}
for l in open(V):
    d = json.loads(l)
    if d["board"] in bl:
        bud[d["board"]] = d["budget_s"]
json.dump(r, open(p, "w"), indent=1)
rows = ["| board | big parts | differ | vote | route_s |", "|---|---|---|---|---|"]
for k, bn in zip(keys, bl):
    b = r["boards"][k]
    rows.append("| %s | %s | %d | %s | %s |" % (bn, ",".join(b["big"]) or "-", b["n_differ"],
                                               "NO VOTE" if b["novote"] else "yes", bud.get(bn, {}).get("route_s")))
(R / "runs/e593/notes.md").write_text("# E593 big-part table (informational)\n" + "\n".join(rows) + "\n")
print("\n".join(rows))
print(sum(1 for x in r["layouts"] if x["route"]), "layouts to route")
