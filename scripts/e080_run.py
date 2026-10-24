import sys; sys.path.insert(0, ".")
import json, os, shutil, subprocess, time
from router.plan import via_free

b = sys.argv[1]
mode = sys.argv[2] if len(sys.argv) > 2 else "conn"
d = "runs/e080/" + ("" if mode == "conn" else mode + "/") + b
inp = "data/boards/" + b + "/input.kicad_pcb"
os.makedirs(d + "/out", exist_ok=True)
if mode == "off":
    os.makedirs(d + "/vf", exist_ok=True)
    shutil.copyfile(inp, d + "/vf/viafree.kicad_pcb")
    info = {}
else:
    info = via_free.run(inp, d + "/vf", 120, d + "/vf_info.json", mode=mode)
src = d + "/vf/viafree.kicad_pcb"
shutil.copyfile(src, d + "/start.kicad_pcb")
for e in (".kicad_pro", ".kicad_dru"):
    if os.path.exists(inp.replace(".kicad_pcb", e)):
        shutil.copyfile(inp.replace(".kicad_pcb", e), d + "/start" + e)
flags = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
t = time.time()
out = d + "/out/routed.kicad_pcb"
subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", d + "/start.kicad_pcb", out, "440", "0"] + flags,
               env=dict(os.environ, PCB_STAGES="1"), timeout=560)
info["v40_s"] = round(time.time() - t)
for name, pcb in (("after_viafree", src), ("final", out)):
    r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", pcb, "--input", inp],
                       capture_output=True, text=True)
    open(d + "/autopsy_" + name + ".txt", "w").write(r.stdout[-4000:])
    r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "partial", pcb, "--input", inp],
                       capture_output=True, text=True)
    info["partial_" + name] = r.stdout.strip()[-300:]
print(json.dumps(info))
