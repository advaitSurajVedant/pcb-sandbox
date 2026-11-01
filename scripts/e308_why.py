"""E308 step 1a: which of the 18 absent-lane nets are gated out, in lanes.json, or exported."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
g = json.load(open(R / "runs/builder/e284/full/karabas/gate.json"))
marked = {n for v in g.values() if v.get("marked") for n in v["nets"]}
t = json.load(open(R / "runs/builder/e306/table.json"))
ab = {r["lane"] for r in t["rows"] if r["in_dsn"] < .5}
L = {l["net"] for l in json.load(open(R / "runs/builder/e299b/karabas/fr-work/lanes.json"))}
print("marked", len(marked), "absent", len(ab))
print("absent not gated-in:", sorted(ab - marked))
print("absent gated-in:", sorted(ab & marked))
print("absent in lanes.json:", sorted(ab & L))
