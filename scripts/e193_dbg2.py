"""E193 debug: lay open k of a board with gridroute (+ flags), DRC, print every new violation. usage: short k [flags...]"""
import json, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, kicad_py, metrics
from router.fr_keepout import fallback, keepout

short, ks, flags = sys.argv[1], [int(x) for x in sys.argv[2].split(",")], sys.argv[3:]
d = ROOT / "runs/builder/e193" / (short + "_dbg")
d.mkdir(parents=True, exist_ok=True)
for f in ("routed.kicad_pcb", "routed.kicad_pro", "input.kicad_pcb", "input.kicad_pro", "input.kicad_dru"):
    if (ROOT / "runs/builder/e190/work" / short / f).exists():
        shutil.copyfile(ROOT / "runs/builder/e190/work" / short / f, d / f)
out, inp, cand = d / "routed.kicad_pcb", d / "input.kicad_pcb", d / "cand.kicad_pcb"
shutil.copyfile(d / "routed.kicad_pro", d / "cand.kicad_pro")
r0 = drc.run(out, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
conns = fallback.connections_pos(r0["report"])
conns.sort(key=lambda c: abs(c[3][0] - c[4][0]) + abs(c[3][1] - c[4][1]))
mi = keepout.board_minima(inp.with_suffix(".kicad_pro"))
old = {json.dumps(v, sort_keys=True) for v in r0["report"].get("violations", [])}
for k in ks:
    net, ua, ub = conns[k][:3]
    p = subprocess.run(["/usr/bin/python3", str(fallback.GRIDROUTE), str(out), str(cand), net, ua, ub, str(mi["min_track_width"]),
                        str(mi["min_clearance"]), str(mi.get("min_copper_edge_clearance", 0.3)), "40", "grid-rules", "grid-net-width", "grid-legal"] + flags,
                       capture_output=True, text=True)
    print("conn", k, net, p.stdout[-80:].strip())
    if '"ok": true' not in p.stdout and '"ok":true' not in p.stdout:
        continue
    kicad_py.run("refill", cand, cand)
    r1 = drc.run(cand, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    n = 0
    for v in r1["report"].get("violations", []):
        if json.dumps(v, sort_keys=True) not in old:
            print(" ", v["type"], v["description"][:90], [(i["description"][:45], i["pos"]) for i in v["items"]][:3])
            n += 1
            if n > 5:
                break
