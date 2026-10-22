import json
from pathlib import Path

p = Path("router/candidates/fr-keepout.json")
d = json.loads(p.read_text())
if "--power-pour-after" not in d["command"]:
    d["command"] = [a for a in d["command"] if a != "--power-pour"] + ["--power-pour-after"]
    d["version"] = 39
    d["note"] = ("v39 (pcb-axzf): v37 command plus --power-pour-after: v37's pipeline untouched with the full budget, then the "
                 "opt-in power pour only in the time left (skipped if under MIN_S+10 s). Informational fast loop, 1 run each: "
                 "mppt-2420-hc clean, +3V3 pour kept, 268 s; Horticulture pour kept nothing (1 open, 1 error: v37's second-pass spread), 316 s. "
                 "runs/builder/fr-keepout-v39/. Earlier: " + d["note"])
    p.write_text(json.dumps(d, indent=1))
pend = Path("registry/pending.txt")
if "fr-keepout@v39" not in pend.read_text():
    pend.write_text(pend.read_text().rstrip("\n") + "\nfr-keepout@v39\n")
