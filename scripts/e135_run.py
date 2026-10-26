"""E135: bus core alone on 120-channel, ribbons slid beside the pad row. usage: e135_run.py A|B  (A=E131+E135, B=+E133)"""
import collections
import json
import os
import subprocess
import sys

arm = sys.argv[1]
d = "runs/builder/e129/"
des = os.path.abspath("runs/builder/e077/e106run106/kitspace_120-channel-test-board/arm8/input.kicad_pcb")
env = dict(os.environ, PCB_E091="1", PCB_E096="1", PCB_E119="1", PCB_E121="1", PCB_CORE_EXP_MULT="16", PCB_E131="1", PCB_E135="1")
if arm == "B":
    env.update(PCB_E133="1", PCB_E133_DES=des)
dump = d + "dump135%s.jsonl" % arm
if os.path.exists(dump):
    os.remove(dump)
env["PCB_E129_DUMP"] = dump
r = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_core", d + "pcbench__kitspace_120-channel-test-board/s0/input.kicad_pcb",
                    d + "core_e135%s.kicad_pcb" % arm, "600", "0", "--core-only"], env=env, capture_output=True, text=True)
out = r.stdout + r.stderr
open(d + "run_e135%s.log" % arm, "w").write(out)
print(arm, r.returncode)
for line in out.splitlines():
    if any(k in line for k in ("dropped_clear", "tracks_written", "Traceback", "Error")):
        print(line[:700])
if os.path.exists(dump):
    rr = [json.loads(x) for x in open(dump)]
    print(len(rr), collections.Counter((x["kind"], x["type"], x["layer"]) for x in rr))
