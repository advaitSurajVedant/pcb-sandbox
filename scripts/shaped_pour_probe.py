"""pcb-jp64 part 1: shaped pours on the STARTER board; how many of the routed board's opens do they join alone?
usage: uv run python scripts/shaped_pour_probe.py <board dir> <shape 1|2|3> [width]
Prints one JSON line."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval import drc, kicad_py, metrics  # noqa: E402
from router.fr_keepout import fallback  # noqa: E402

d = Path(sys.argv[1])
shape = int(sys.argv[2])
w = float(sys.argv[3]) if len(sys.argv) > 3 else 0.25
work = Path(os.environ.get("TMPDIR", "/tmp")) / f"shaped_probe{shape}"
work.mkdir(exist_ok=True)
inp = d / "input.kicad_pcb"
for ext in (".kicad_pro", ".kicad_dru"):
    for n in ("cur", "next"):
        shutil.copyfile(d / ("input" + ext), work / (n + ext))
r = drc.run(d / "routed.kicad_pcb", rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
opens = fallback.connections_pos(r["report"])
base = drc.run(inp, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
segs = {}
for net, _a, _b, p, q in opens:
    segs.setdefault(net, []).append([p[0], p[1], q[0], q[1]])
spec = []
for i, (net, ss) in enumerate(sorted(segs.items())):
    spec.append({"net": net, "layer": "F.Cu", "width": w, "segs": ss, "priority": 1 + i})
if shape == 2:
    spec = [dict(s, priority=(5 if s["net"] == "+3V3" else 1)) for s in spec]
elif shape == 3:  # +3V3 first, GND subtracts +3V3 segments grown by 0.1
    sub = [x + [w + 0.2] for x in segs.get("+3V3", [])]
    spec = [dict(s, subtract=sub) if s["net"] == "GND" else s for s in spec]
src = inp
if shape == 4:  # whole-board GND on Top, then a detour +3V3 zone below the pin row at a higher priority
    from router.fr_keepout import pour  # noqa: E402
    pour._pcbnew(["zone", str(inp), str(work / "gnd.kicad_pcb"), "GND", "F.Cu", str(d / "input.kicad_pro")])
    src = work / "gnd.kicad_pcb"
    spec = [{"net": "+3V3", "layer": "F.Cu", "width": w, "priority": 50,
             "segs": [[124.75, 80.66, 124.75, 82.3], [124.75, 82.3, 129.4, 82.3], [129.4, 82.3, 129.4, 81.2]]}]
sp = work / "spec.json"
sp.write_text(json.dumps(spec))
o = subprocess.run(["/usr/bin/python3", "scripts/shaped_zone.py", str(src), str(work / "next.kicad_pcb"), str(sp)],
                   capture_output=True, text=True)
if o.returncode:
    print(o.stderr[-400:])
    sys.exit(1)
kicad_py.run("refill", work / "next.kicad_pcb", work / "next.kicad_pcb")
r2 = drc.run(work / "next.kicad_pcb", rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
still = {frozenset(c[1:3]) for c in fallback.connections_pos(r2["report"])}
joined = [o_ for o_ in opens if frozenset(o_[1:3]) not in still]
pj = work / "pairs.json"
pj.write_text(json.dumps([[n, p[0], p[1], q[0], q[1]] for n, _a, _b, p, q in opens]))
o2 = subprocess.run(["/usr/bin/python3", "scripts/shaped_pairs.py", str(work / "next.kicad_pcb"), str(pj)],
                    capture_output=True, text=True)
pr = json.loads(o2.stdout) if o2.stdout.strip() else {"k": -1, "err": o2.stderr[-300:]}
# the pair-id measure (joined) is void on the starter (its ratsnest pairs differ); k comes from pad connectivity
print(json.dumps({"shape": shape, "width": w, "opens": len(opens), "k": pr["k"], "pairs": pr.get("pairs"),
                  "err": pr.get("err"), "starter_errors": base["errors"], "errors_after": r2["errors"]}))
