"""Before/after DRC opens, errors, shorts for each runs/builder/e260/<board>/ (routed saved before? uses orig path)."""
import glob, json, os, sys
sys.path.insert(0, ".")
from router.fr_keepout import local_fill as lf

for f in sorted(glob.glob("runs/autopsy/own-finisher@v1-e14-c1/dev-v2-rs2/pcbench__*.json")):
    d = json.load(open(f))
    name = os.path.basename(f)[:-5][8:40]
    wd = f"runs/builder/e260/{name}"
    if not os.path.exists(wd + "/result.json"):
        continue
    po = {o["net"] for o in d["list"] if o.get("power")}
    inp = wd + "/input.kicad_pcb"
    b = lf.score(__import__("pathlib").Path(d["routed"]), __import__("pathlib").Path(inp))
    a = lf.score(__import__("pathlib").Path(wd + "/routed.kicad_pcb"), __import__("pathlib").Path(inp))
    pw = lambda s: sum(1 for c in s[0] if c[0] in po)
    print(name[:14], "opens", len(b[0]), "->", len(a[0]), "power", pw(b), "->", pw(a), "err", b[1], "->", a[1], "shorts", b[2], "->", a[2], flush=True)
