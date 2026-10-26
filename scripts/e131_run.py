"""E131: bus core alone on 120-channel, ribbons from in-pad vias (PCB_E131=1; E130 retry). usage: e131_run.py"""
import collections
import json
import os
import subprocess

d = "runs/builder/e129/"
env = dict(os.environ, PCB_E091="1", PCB_E096="1", PCB_E119="1", PCB_E121="1", PCB_CORE_EXP_MULT="16", PCB_E131="1")
dump = d + "dump131.jsonl"
if os.path.exists(dump):
    os.remove(dump)
env["PCB_E129_DUMP"] = dump
r = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_core", d + "pcbench__kitspace_120-channel-test-board/s0/input.kicad_pcb",
                    d + "core_e131.kicad_pcb", "600", "0", "--core-only"], env=env, capture_output=True, text=True)
out = r.stdout + r.stderr
open(d + "run_e131.log", "w").write(out)
print(r.returncode)
for line in out.splitlines():
    if any(k in line for k in ("dropped_clear", "tracks_written")):
        print(line[:900])
if os.path.exists(dump):
    rr = [json.loads(x) for x in open(dump)]
    print(len(rr), collections.Counter((x["kind"], x["type"], x["layer"]) for x in rr))
