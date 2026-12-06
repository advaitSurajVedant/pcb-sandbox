"""E582: summarise p0_designer_all.json, ignoring the rules-file diff reason (an artifact of comparing a reference board)."""
import json
d = json.load(open("runs/e582/p0_designer_all.json"))
bad = 0
kinds = {"overlap": 0, "outside": 0}
for b, v in d.items():
    if v["n"] - 1 > 0:
        bad += 1
        for r in v["reasons"]:
            if r.startswith("placed board differs"):
                continue
            kinds["outside" if "outside" in r else "overlap"] += 1
print(json.dumps({"boards": len(d), "real_fail": bad, "reasons_seen(first6)": kinds}))
