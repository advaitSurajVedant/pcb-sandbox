"""E193 debug: lay one P8000 open with gridroute, DRC, print the new hole_clearance items."""
import json, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, kicad_py, metrics
from router.fr_keepout import fallback, keepout

short = sys.argv[1] if len(sys.argv) > 1 else "P8000"
k = int(sys.argv[2]) if len(sys.argv) > 2 else 0
d = ROOT / "runs/builder/e193" / short
d.mkdir(parents=True, exist_ok=True)
for f in ("routed.kicad_pcb", "routed.kicad_pro", "input.kicad_pcb", "input.kicad_pro"):
    shutil.copyfile(ROOT / "runs/builder/e190/work" / short / f, d / f)
out, inp = d / "routed.kicad_pcb", d / "input.kicad_pcb"
cand = d / "cand.kicad_pcb"
shutil.copyfile(d / "routed.kicad_pro", d / "cand.kicad_pro")
r0 = drc.run(out, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
conns = fallback.connections_pos(r0["report"])
conns.sort(key=lambda c: abs(c[3][0] - c[4][0]) + abs(c[3][1] - c[4][1]))
print("opens", len(conns))
mi = keepout.board_minima(inp.with_suffix(".kicad_pro"))
net, ua, ub = conns[k][:3]
p = subprocess.run(["/usr/bin/python3", str(fallback.GRIDROUTE), str(out), str(cand), net, ua, ub, str(mi["min_track_width"]),
                    str(mi["min_clearance"]), str(mi.get("min_copper_edge_clearance", 0.3)), "30", "grid-rules", "grid-net-width", "grid-legal"] + (["grid-padclr"] if "--fix" in sys.argv else []),
                   capture_output=True, text=True)
print(p.stdout[-300:])
kicad_py.run("refill", cand, cand)
r1 = drc.run(cand, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
old = {json.dumps(v, sort_keys=True) for v in r0["report"].get("violations", [])}
n = 0
for v in r1["report"].get("violations", []):
    if json.dumps(v, sort_keys=True) not in old and v["type"] in ("hole_clearance", "clearance"):
        print(v["type"], v["description"], [(i["description"][:60], i["pos"]) for i in v["items"]])
        n += 1
        if n > 4:
            break
