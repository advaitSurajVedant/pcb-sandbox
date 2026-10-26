"""E130: bus core alone on 120-channel with PCB_E130=1 (ribbon retried on the other layer). usage: e130_run.py [1|0]"""
import collections
import json
import os
import subprocess
import sys

on = sys.argv[1] if len(sys.argv) > 1 else "1"
d = "runs/builder/e129/"
env = dict(os.environ, PCB_E091="1", PCB_E096="1", PCB_E119="1", PCB_E121="1", PCB_CORE_EXP_MULT="16", PCB_E130=on)
dump = d + "dump130_%s.jsonl" % on
if os.path.exists(dump):
    os.remove(dump)
env["PCB_E129_DUMP"] = dump
r = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_core", d + "pcbench__kitspace_120-channel-test-board/s0/input.kicad_pcb",
                    d + "core_e130_%s.kicad_pcb" % on, "600", "0", "--core-only"], env=env, capture_output=True, text=True)
out = r.stdout + r.stderr
open(d + "run_e130_%s.log" % on, "w").write(out)
print(r.returncode)
for line in out.splitlines():
    if any(k in line for k in ("dropped_clear", "tracks_written")):
        print(line[:900])
if os.path.exists(dump):
    rr = [json.loads(x) for x in open(dump)]
    print(len(rr), collections.Counter((x["kind"], x["type"], x["layer"]) for x in rr))
