import json, os, subprocess, sys, tempfile
b = sys.argv[1]
d = tempfile.mkdtemp()
env = dict(os.environ, E318_SHORT="1", E336_SPLIT="1")
out = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.lane_ribbon_lay",
                      "runs/builder/e336/work/%s/split_all/input.kicad_pcb" % b, d + "/o.kicad_pcb"],
                     env=env, capture_output=True, text=True).stdout
l = json.loads(out.strip().splitlines()[-1])
for g in l["groups"]:
    if g.get("why") == "no_path" or g.get("split_dbg"):
        print(g["wires"], g.get("laid"), g.get("run_mm"), g.get("split_dbg"))
