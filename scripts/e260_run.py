"""E260 step 1: python3 scripts/e260_run.py <board-substring> [max_s]. Copies the saved finisher board to
runs/builder/e260/<name>/ and tries local fills on its power opens. Prints one JSON summary."""
import glob, json, os, shutil, sys, time
sys.path.insert(0, ".")
from router.fr_keepout import local_fill

key = sys.argv[1]
mx = float(sys.argv[2]) if len(sys.argv) > 2 else 500
f = [x for x in glob.glob("runs/autopsy/own-finisher@v1-e14-c1/dev-v2-rs2/pcbench__*.json") if key in x][0]
d = json.load(open(f))
name = os.path.basename(f)[:-5][8:40]
wd = f"runs/builder/e260/{name}"
os.makedirs(wd, exist_ok=True)
src = d["routed"]
dst = wd + "/routed.kicad_pcb"
inp = wd + "/input.kicad_pcb"
for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
    for s, t in ((src, dst), (d["input"], inp)):
        s2 = os.path.splitext(s)[0] + ext
        if os.path.exists(s2):
            shutil.copyfile(s2, os.path.splitext(t)[0] + ext)
po = [o for o in d["list"] if o.get("power")]
t0 = time.monotonic()
r = local_fill.local_fill(dst, inp, po, t0 + mx, log=lambda *a: print(*a, file=sys.stderr, flush=True))
r["board"] = name
r["s"] = round(time.monotonic() - t0)
json.dump(r, open(wd + "/result.json", "w"))
print(json.dumps({k: v for k, v in r.items() if k != "detail"}))
