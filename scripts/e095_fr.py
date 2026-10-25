"""E095 step 1: Freerouting (v40 settings: 1 thread, 380 s) on the signal nets with our power copper fixed; import, autopsy, count."""
import json, os, subprocess, sys
sys.path.insert(0, os.getcwd())
O = "runs/builder/e095"
INP = "runs/eval/fr-keepout@v48-e12-r1/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0/input.kicad_pcb"
r = subprocess.run(["uv", "run", "python", "scripts/e094_probe_run.py", f"{O}/sig.dsn", f"{O}/fr", "runs/builder/e094/pw.json"],
                   capture_output=True, text=True)
print(r.stdout[-1500:], r.stderr[-300:])
from eval import kicad_py
print(kicad_py.run("import-ses", f"{O}/power.kicad_pcb", f"{O}/fr/sig.ses", f"{O}/final.kicad_pcb"))
r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", f"{O}/final.kicad_pcb", "--input", INP, "--json", f"{O}/final.json"],
                   capture_output=True, text=True)
r = subprocess.run(["python3", "scripts/e095_count.py", f"{O}/final.json"], capture_output=True, text=True)
print(r.stdout[-1500:])
r = subprocess.run(["python3", "scripts/e095_drc.py", f"{O}/final.kicad_pcb"], capture_output=True, text=True)
print(r.stdout[-800:], r.stderr[-300:])
