"""pcb-r0xj part 1: FULL-connection GND pour + path-searched detour pours for the other open power nets.
usage: uv run python scripts/detour_pour_probe.py <Referee board dir> <A|B> [GND]
A: zones on the starter (input.kicad_pcb); B: on routed.kicad_pcb. Opens always come from the routed board.
Prints one JSON line."""
import json
import os
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval import drc, kicad_py, metrics  # noqa: E402
from router.fr_keepout import fallback, pour  # noqa: E402

d = Path(sys.argv[1])
form = sys.argv[2]
gnd = "GND"
W, C = (sys.argv[3], sys.argv[4]) if len(sys.argv) > 4 else ("0.25", "0.1")
work = Path(os.environ.get("TMPDIR", "/tmp")) / ("detour_" + form + "_" + d.parents[0].name[-12:] + str(abs(hash(str(d))) % 997))
work.mkdir(exist_ok=True, parents=True)
inp = d / "input.kicad_pcb"
src0 = inp if form == "A" else d / "routed.kicad_pcb"
for n in ("cur", "next", "gnd"):
    shutil.copyfile(d / "input.kicad_pro", work / (n + ".kicad_pro"))
    shutil.copyfile(d / "input.kicad_dru", work / (n + ".kicad_dru"))
shutil.copyfile(src0, work / "src.kicad_pcb")
shutil.copyfile(d / "input.kicad_pro", work / "src.kicad_pro")


def run(p):
    return drc.run(p, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)


def keys(r):
    return Counter(v["type"] for v in (r["report"].get("violations") or []))


rr = run(d / "routed.kicad_pcb")
opens = fallback.connections_pos(rr["report"])
base = run(src0)
pour._pcbnew(["zone", str(src0), str(work / "gnd.kicad_pcb"), gnd, "F.Cu", str(d / "input.kicad_pro"), "FULL"])
spec, paths = [], {}
for net, _a, _b, p, q in opens:
    if net == gnd:
        continue
    o = subprocess.run(["/usr/bin/python3", "scripts/detour_path.py", str(src0), net, str(p[0]), str(p[1]), str(q[0]), str(q[1]), "0.05", W, C],
                       capture_output=True, text=True)
    j = json.loads(o.stdout) if o.stdout.strip() else {"path": None, "err": o.stderr[-300:]}
    paths[net] = {k: j.get(k) for k in ("len", "err", "width")}
    if not j["path"]:
        continue
    pp = j["path"]
    spec.append({"net": net, "layer": "F.Cu", "width": j["width"], "priority": 50 + len(spec),
                 "segs": [[a[0], a[1], b[0], b[1]] for a, b in zip(pp, pp[1:])]})
sp = work / "spec.json"
sp.write_text(json.dumps(spec))
o = subprocess.run(["/usr/bin/python3", "scripts/shaped_zone.py", str(work / "gnd.kicad_pcb"), str(work / "next.kicad_pcb"), str(sp)],
                   capture_output=True, text=True)
if o.returncode:
    print(o.stderr[-400:])
    sys.exit(1)
kicad_py.run("refill", work / "next.kicad_pcb", work / "next.kicad_pcb")
r2 = run(work / "next.kicad_pcb")
pj = work / "pairs.json"
pj.write_text(json.dumps([[n, p[0], p[1], q[0], q[1]] for n, _a, _b, p, q in opens]))
o2 = subprocess.run(["/usr/bin/python3", "scripts/shaped_pairs.py", str(work / "next.kicad_pcb"), str(pj)],
                    capture_output=True, text=True)
pr = json.loads(o2.stdout) if o2.stdout.strip() else {"k": -1, "err": o2.stderr[-300:]}
new = keys(r2) - keys(base)
print(json.dumps({"form": form, "opens": len(opens), "k": pr["k"], "new_errors": sum(new.values()), "types": dict(new),
                  "paths": paths, "pairs": [(p["net"], p["a"], p["b"], int(p["joined"])) for p in pr.get("pairs", [])], "err": pr.get("err"), "base_errors": base["errors"],
                  "after_errors": r2["errors"], "work": str(work)}))
