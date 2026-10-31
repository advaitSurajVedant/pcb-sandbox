import json
from pathlib import Path
O = Path("runs/builder/e288")
rows = []
res = {}
for b in ("karabas", "srambo"):
    d = {a: json.load(open(O / (b + "_" + a + ".json"))) for a in ("off", "all", "gated")}
    for a in ("off", "all", "gated"):
        x = d[a]
        f = x["fin"]
        added = sorted(set(x["before"]["lane_open"]) - set(d["off"]["before"]["lane_open"])) if a != "off" else []
        joined = [n for n in added if n not in x["after"]["lane_open"]]
        laid = sum(x["before"]["lane_open"][n][0] for n in added)
        kept = sum(x["before"]["lane_open"][n][1] for n in added)
        r = dict(open_b=x["before"]["open"], open_a=x["after"]["open"], mm_b=x["before"]["kept_mm"], mm_a=x["after"]["kept_mm"],
                 added=len(added), joined=len(joined), laid=round(laid), kept=round(kept),
                 new_drc=f.get("new_drc"), new_shorts=f.get("new_shorts"), fin_kept=f["kept"])
        res[b + "_" + a] = r
        rows.append("%-8s%-6s open %s->%s keptmm %s->%s addedlaned %s joined %s lanemm laid/kept %s/%s newDRC %s shorts %s" % (
            b, a, r["open_b"], r["open_a"], r["mm_b"], r["mm_a"], r["added"], r["joined"], r["laid"], r["kept"], r["new_drc"], r["new_shorts"]))
(O / "s1.json").write_text(json.dumps(res))
(O / "s1.md").write_text("# E288 s1 (informational)\n" + "\n".join(rows) + "\n")
print("\n".join(rows))
