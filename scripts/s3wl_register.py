import json
from pathlib import Path
p = Path("router/candidates/fr-keepout.json")
d = json.loads(p.read_text())
if "--power-pour" not in d["command"]:
    d["command"].append("--power-pour")
    d["version"] = 38
    d["note"] = ("v38 (pcb-s3wl): v37 command plus --power-pour (after the stub cleanup, one pcbnew-filled zone per net that still has an open, "
                 "inside Edge.Cuts and outside keep-outs, kept only if it closes >= 1 open with no new DRC error or short; keeps 30 s of the budget). "
                 "Informational, stored v37 r1 routes, no routing: mppt-2420-hc (large) 1 -> 0 opens, 0 errors, 0 shorts; ponchoeduciaaiot 2 -> 1; "
                 "5 clean boards byte-identical; T0 reads 'zone added' until the e11 pour rule. runs/builder/pcb-s3wl/part2/. Earlier: " + d["note"])
    p.write_text(json.dumps(d, indent=1))
pend = Path("registry/pending.txt")
if "fr-keepout@v38" not in pend.read_text():
    pend.write_text(pend.read_text().rstrip("\n") + "\nfr-keepout@v38\n")
