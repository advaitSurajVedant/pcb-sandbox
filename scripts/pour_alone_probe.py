"""pcb-3b49 part 1: do filled pours on the STARTER board alone join the connections open in v39's routed board?
usage: uv run python scripts/pour_alone_probe.py <board dir with input.* and routed.kicad_pcb> <net,net,...>
Prints one JSON line."""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval import drc, kicad_py, metrics  # noqa: E402
from router.fr_keepout import fallback, pour  # noqa: E402

d = Path(sys.argv[1])
nets = sys.argv[2].split(",")
work = Path(__import__("os").environ.get("TMPDIR", "/tmp")) / "pour_probe"
work.mkdir(exist_ok=True)
inp = d / "input.kicad_pcb"
for ext in (".kicad_pro", ".kicad_dru"):
    if (d / ("input" + ext)).exists():
        shutil.copyfile(d / ("input" + ext), work / ("cur" + ext))
        shutil.copyfile(d / ("input" + ext), work / ("next" + ext))
cur = work / "cur.kicad_pcb"
nxt = work / "next.kicad_pcb"
shutil.copyfile(inp, cur)
pro = str(d / "input.kicad_pro")
opens = None
r = drc.run(d / "routed.kicad_pcb", rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
opens = {frozenset(c[1:3]): c[0] for c in fallback.connections_pos(r["report"])}
used = []
for net in nets:
    order = pour._pcbnew(["layers", str(cur), net])["order"]
    only = [x.split(":")[1] for x in sys.argv[3].split(",") if x.split(":")[0] == net] if len(sys.argv) > 3 else None
    for lay in (only if only is not None else order[:2]):
        pour._pcbnew(["zone", str(cur), str(nxt), net, lay, pro])
        kicad_py.run("refill", nxt, nxt)
        shutil.copyfile(nxt, cur)
        used.append(f"{net}@{lay}")
r2 = drc.run(cur, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
still = {frozenset(c[1:3]) for c in fallback.connections_pos(r2["report"])}
joined = [k for k in opens if k not in still]
import subprocess  # noqa: E402
_o = subprocess.run(["/usr/bin/python3", str(Path(__file__).with_name("pour_alone_pads.py")), str(cur),
                     json.dumps([["U1", "8"], ["U1", "47"], ["U1", "23"], ["U1", "35"], ["C32", "1"], ["U1", "24"]])], capture_output=True, text=True)
print(_o.stdout.strip()[-500:] or _o.stderr[-300:])
print(json.dumps({"opens_routed": len(opens), "open_nets": sorted(set(opens.values())), "pours": used,
                  "joined_by_pour_alone": len(joined), "starter_opens_after_pours": len(still),
                  "errors": r2["errors"]}))
