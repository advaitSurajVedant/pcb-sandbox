import os, subprocess, json, sys
from pathlib import Path
base = Path(sys.argv[1])
far = sys.argv[2:]
for b in (6, 7, 8):
    w = base / ("b%d" % b)
    for cc in (0, 8, 100):
        env = dict(os.environ, E223_VIAS="1", E223_COSTBOARD=str(w / "ripped.kicad_pcb"), E223_CROSS=str(cc))
        r = subprocess.run(["/usr/bin/python3", "router/core/trunk.py", str(w / "free.kicad_pcb"), str(w / "plan.json"), str(w / "dbg.kicad_pcb"), str(w / "dbg.json"),
                            "--inner", "1", "--c1", "1", "--sv", "1", "--minseg", "--lock"] + far, env=env, capture_output=True, text=True)
        r2 = subprocess.run(["/usr/bin/python3", "router/bundle_after.py", "--helper", "room", str(w / "ripped.kicad_pcb"), str(w / "dbg.kicad_pcb"), str(w / "dbgroom.kicad_pcb"), str(w / "nets.json"), "99"], capture_output=True, text=True)
        d = json.loads((w / "dbg.json").read_text())["bundles"][0]
        import re
        print(b, cc, d.get("laid"), d.get("astar"), d.get("why"), re.findall(r"RESULT=(-?\d+)", r2.stdout))
