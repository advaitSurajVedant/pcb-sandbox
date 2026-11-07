import json
from pathlib import Path
R = Path(__file__).resolve().parents[1] / "runs/builder/e414"
L = ["# E414 s2: pair lifts and lift-radius sweep (informational)", "",
     "Base runs/builder/e411/w<k>_out. Whole-board box, cap lifted. Each connection laid ALONE on a fresh copy (fixes s1 order caveat). Lift = that net's tracks+vias, pads kept. Script scripts/e414_pairs.py; data s2_w<k>.json.", ""]
for wi in range(3):
    d = json.load(open(R / ("s2_w%d.json" % wi)))
    keys = list(d["objs"])
    L += ["## w%d: sets lifted -> laid (per connection)" % wi, "| set | lifted items | " + " | ".join(k.split(" (")[0] for k in keys) + " |",
          "|---|---|" + "---|" * len(keys)]
    for s, v in d["sets"].items():
        L.append("| %s | %d | " % (s, v["lifted"]) + " | ".join("laid" if v["res"].get(k) else "no" for k in keys) + " |")
    nf = {k: v["border"].get(k) for s, v in d["sets"].items() for k in v.get("border", {})}
    L += ["", "Border cells of failed arms (own net, other two nets), last failing set per connection: " + "; ".join("%s %s" % (k.split(" (")[0], v) for k, v in nf.items()), "",
          "Radius sweep (smallest set; tracks+vias within r mm of the a-b straight line; None = whole board):"]
    for k, v in d["radius"].items():
        if not v.get("set"):
            L.append("- %s: no set of the 4 candidates lays it" % k.split(" (")[0])
            continue
        L.append("- %s set %s: " % (k.split(" (")[0], "+".join(v["set"])) + ", ".join("r=%s lifted %d -> %s" % (r, v[r]["lifted"], v[r]["found"]) for r in ("2", "5", "10", "None") if r in v))
    L.append("")
(R / "s2.md").write_text("\n".join(L))
print(len(L))
