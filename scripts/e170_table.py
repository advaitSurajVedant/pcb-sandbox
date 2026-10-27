import json, re, collections
from pathlib import Path
OUT = Path("runs/builder/e170")
viol = json.load(open(OUT / "viol.json"))
holes = collections.defaultdict(lambda: {"n": 0, "actual": [], "clr": set(), "nets": set()})
other = collections.Counter()
onets = collections.defaultdict(set)
for v in viol:
    its = [i["description"] for i in v["items"]]
    nets = set(re.findall(r"\[([^\]]+)\]", " ".join(its))) - {"<no net>"}
    if v["type"] == "hole_clearance":
        m = re.search(r"pad clearance ([\d.]+) mm; actual ([\d.]+)", v["description"])
        name = next((re.search(r"of (\S+)", i).group(1) for i in its if "NPTH" in i), "?")
        k = holes[name]
        k["n"] += 1
        k["clr"].add(m.group(1))
        k["actual"].append(float(m.group(2)))
        k["nets"] |= nets
    else:
        other[v["type"]] += 1
        onets[v["type"]] |= nets
res = {"hole_clearance": {h: {"errors": d["n"], "rule_mm": sorted(d["clr"]), "min_actual": min(d["actual"]),
                              "nets": sorted(d["nets"])} for h, d in holes.items()},
       "other": dict(other), "other_nets": {k: sorted(v) for k, v in onets.items()}}
(OUT / "holes.json").write_text(json.dumps(res, indent=1))
print({h: (d["errors"], d["rule_mm"], d["min_actual"]) for h, d in res["hole_clearance"].items()})
print(res["other"], len({n for d in res["hole_clearance"].values() for n in d["nets"]}))
