"""Fake router arm for test_two_arm: writes a board marked with its via env, prints a JSON line; arm B (via set) is slower."""
import json
import os
import sys
import time

inp, out, budget, seed = sys.argv[1:5]
via = os.environ.get("PCB_E143_VIA", "")
time.sleep(0.2 if not via else 1.5)
open(out, "w").write("board via=%s\n" % via)
os.makedirs(os.path.join(os.path.dirname(out), "stages"), exist_ok=True)
open(os.path.join(os.path.dirname(out), "stages", "01-x.kicad_pcb"), "w").write("s")
print("log noise")
print(json.dumps({"arm_via": via, "stages_env": os.environ.get("PCB_STAGES", "")}))
