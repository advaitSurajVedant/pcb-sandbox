import sys, json
sys.path.insert(0, "router"); sys.path.insert(0, ".")
import e236_job as J
print(json.dumps(J.arm_k("runs/builder/e236/K")))
