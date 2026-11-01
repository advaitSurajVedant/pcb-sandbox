"""E310: karabas lanes (E308 B) vs Router v40, per stage; causes; lane-blocked share; bus mm split. Writes runs/builder/e310/table.json"""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, geom, metrics, sexpr
B = ROOT / "runs/builder/e308/B/karabas"; V = ROOT / "runs/builder/fastloop/v40-e14/karabas-nano_karabas-nano-revB"
INP = B / "input.kicad_pcb"; OUT = ROOT / "runs/builder/e310"; OUT.mkdir(exist_ok=True)
def unc(d):
    r = {}
    for s in sorted((d / "stages").glob("*.kicad_pcb")):
        r[s.stem] = drc.run(s, rules_from=INP, severity_overrides=metrics.POLICY)["unconnected"]
    return r
def autopsy(p):
    o = OUT / ("B_" + p.stem + ".json")
    subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", str(p), "--input", str(INP), "--json", str(o)], cwd=ROOT, capture_output=True)
    return json.loads(o.read_text())
base = {geom.uuid_of(c) for c in geom.copper(sexpr.parse_file(INP)) if geom.uuid_of(c)}
t = sexpr.parse_file(B / "stages/01-ribbons.kicad_pcb"); nm = geom.netmap(t)
lane_nets = {geom.net_of(c, nm) for c in geom.copper(t) if geom.uuid_of(c) and geom.uuid_of(c) not in base}
res = dict(v40_unconnected=unc(V), B_unconnected=unc(B), lane_nets=len(lane_nets))
for nm_, p in (("B02", B / "stages/02-import.kicad_pcb"), ("B15", B / "stages/15-last_pass.kicad_pcb")):
    a = autopsy(p); L = a["list"]
    res[nm_] = dict(opens=a["opens"], classes=a["classes"],
        wires_blocked_by_lane_net=sum(1 for o in L if o["class"] == "wires" and set(o["blockers"]) & lane_nets),
        wires_no_lane_net=sum(1 for o in L if o["class"] == "wires" and not set(o["blockers"]) & lane_nets),
        any_open_blocked_by_lane_net=sum(1 for o in L if set(o["blockers"]) & lane_nets))
    res[nm_]["open_nets"] = sorted({o["net"] for o in L})
open_nets = set(res["B15"]["open_nets"])
def kept(d):
    bl = json.loads((d / "bundles.json").read_text())["list"]
    w = sum(b["ours_mm"] for b in bl if open_nets & set(b["nets"])); n = sum(b["ours_mm"] for b in bl if not open_nets & set(b["nets"]))
    return dict(with_open_net_on_B=round(w, 1), without=round(n, 1))
res["bus_mm_B"] = kept(B); res["bus_mm_v40"] = kept(V)
(OUT / "table.json").write_text(json.dumps(res, indent=1))
print(json.dumps({k: res[k] for k in ("v40_unconnected", "B_unconnected", "bus_mm_B", "bus_mm_v40")}))
for k in ("B02", "B15"): print(k, {x: y for x, y in res[k].items() if x != "open_nets"})
