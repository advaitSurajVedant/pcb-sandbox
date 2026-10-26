"""E129: run the bus-vias core alone on the copied 120-channel input. usage: e129_run.py [dump|off]"""
import os
import subprocess
import sys

mode = sys.argv[1] if len(sys.argv) > 1 else "dump"
d = "runs/builder/e129/"
env = dict(os.environ, PCB_E091="1", PCB_E096="1", PCB_E119="1", PCB_E121="1", PCB_CORE_EXP_MULT="16")
out = d + ("core_dump.kicad_pcb" if mode == "dump" else "core_off.kicad_pcb")
if mode == "dump":
    env["PCB_E129_DUMP"] = d + "dump.jsonl"
    if os.path.exists(d + "dump.jsonl"):
        os.remove(d + "dump.jsonl")
r = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_core", d + "pcbench__kitspace_120-channel-test-board/s0/input.kicad_pcb", out, "600", "0", "--core-only"],
                   env=env, capture_output=True, text=True)
open(d + "run_" + mode + ".log", "w").write(r.stdout + r.stderr)
print(r.returncode, [l[:300] for l in (r.stdout + r.stderr).splitlines() if "dropped_clear" in l or "tracks_written" in l][:4])
