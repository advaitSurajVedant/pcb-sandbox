"""E313: run the lane-laying step alone on P8000 and print each DA lane's net as written on the board file."""
import json
import os
import re
import subprocess

src = "runs/builder/e313/dry2/input.kicad_pcb"
dst = os.environ.get("TMPDIR", "/tmp") + "/rib.kicad_pcb"
env = dict(os.environ, E295_CAP="1", E295_TIGHT="1", E308_ARM="B")
r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.lane_ribbon_lay", src, dst], capture_output=True, text=True, env=env, timeout=300)
open(dst + ".err", "w").write(r.stderr)
res = json.loads(r.stdout.strip().splitlines()[-1])
t = open(dst).read()
ids = dict(re.findall(r'\(net (\d+) "([^"]*)"\)', t))
print([(l["net"], l["pts"][0]) for l in res["lanes"] if "DA" in l["net"]])
for m in re.finditer(r'\(segment\s+\(start ([-\d.]+) ([-\d.]+)\).*?\(net (\d+)\)', t, flags=re.S):
    if m.group(1).startswith("145.03"):
        print(m.group(1), m.group(2), ids[m.group(3)])
