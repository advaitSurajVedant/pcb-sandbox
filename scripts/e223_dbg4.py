import os, subprocess, sys
w = sys.argv[1]
env = dict(os.environ, E223_VIAS="1", E223_DBG="1")
r = subprocess.run(["/usr/bin/python3", "router/core/trunk.py", w + "/free.kicad_pcb", w + "/plan.json", w + "/dbg.kicad_pcb", w + "/dbg.json",
                    "--inner", "1", "--c1", "1", "--sv", "1", "--minseg", "--lock", "--far", "1"], env=env, capture_output=True, text=True)
print([l[:150] for l in r.stdout.splitlines() if l.startswith("find")][:6])
