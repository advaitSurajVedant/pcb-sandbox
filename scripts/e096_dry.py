"""E096 dry check: core only (PCB_E091=1, PCB_E096 default 1) on a bus board, KiCad DRC errors, nets laid.
usage: /usr/bin/python3 scripts/e096_dry.py <board> [budget_s] [core.kicad_pcb to only measure]"""
import collections
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = "/home/advait/pcb-sandbox"
b = sys.argv[1]
budget = sys.argv[2] if len(sys.argv) > 2 else "150"
src = f"{ROOT}/runs/builder/e077/e092run/{b}/arm0"
d = f"{ROOT}/runs/builder/e096/{b}"
os.makedirs(d, exist_ok=True)
for ext in (".kicad_pro", ".kicad_dru"):
    if os.path.isfile(src + "/input" + ext):
        shutil.copyfile(src + "/input" + ext, d + "/core" + ext)
env = dict(os.environ, PCB_E091="1", PCB_E096=os.environ.get("PCB_E096", "1"))
r = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_core", src + "/input.kicad_pcb", d + "/core.kicad_pcb",
                    budget, "0", "--core-only"], capture_output=True, text=True, cwd=ROOT, env=env, timeout=540)
open(d + "/core.log", "w").write("\n".join(x for x in (r.stdout + r.stderr).splitlines() if "Debug:" not in x)[-3000:])
subprocess.run([ROOT + "/tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-error", "--output",
                d + "/drc.json", d + "/core.kicad_pcb"], capture_output=True, timeout=500)
v = json.load(open(d + "/drc.json"))["violations"]
txt = open(d + "/core.kicad_pcb").read()
nets = set(re.findall(r"\(segment[^\n]*\n(?:[^\n]*\n){0,6}?\s*\(net (\d+)\)", txt))
print(json.dumps({"board": b, "drc": dict(collections.Counter(x["type"] for x in v)), "segs": txt.count("(segment"),
                  "nets_with_segs": len(nets),
                  "summary": [x[:300] for x in r.stdout.splitlines() if "BUNDLE_CORE_SUMMARY" in x]}))
