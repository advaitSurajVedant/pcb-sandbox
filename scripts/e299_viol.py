"""E299: DRC violation types of the import snapshot, split by whether a lane item is named. usage: e299_viol.py <board>"""
import collections, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, geom, metrics, sexpr
d = ROOT / "runs/builder/e299" / sys.argv[1]


def uu(p):
    return {geom.uuid_of(c) for c in sexpr.parse_file(p) if sexpr.head(c) in geom.COPPER_KINDS}


lane = uu(d / "stages/01-ribbons.kicad_pcb")
imp = d / "stages/02-import.kicad_pcb"
r = drc.run(imp, rules_from=d / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)["report"]
c = collections.Counter()
for v in r["violations"]:
    ids = [it.get("uuid") for it in v.get("items") or []]
    c[(v["type"], "lane" if any(i in lane for i in ids) else "nolane")] += 1
print(dict(c))
print("lane uuids kept in import:", len(lane & uu(imp)), "of", len(lane))
(d / "viol.json").write_text(json.dumps({str(k): v for k, v in c.items()}))
