"""E508: which dev-v2 boards have pads whose own clearance beats the default by >0.3 mm (the ring check). Informational."""
import json, sys
from pathlib import Path
sys.path.insert(0, ".")
from router.fr_keepout import rules
from eval import sexpr

m = json.load(open("data/manifests/dev-v2.json"))
res = {}
for i in m["ids"]:
    d = Path("data/boards") / i
    if not (d / "input.kicad_pcb").exists():
        d = Path("data/boards") / ("pcbench__" + i)
    pcb = d / "input.kicad_pcb"
    if not pcb.exists():
        res[i] = "missing"; continue
    try:
        pro = json.load(open(d / "input.kicad_pro"))
        dflt = pro["net_settings"]["classes"][0]["clearance"] * 1000
    except Exception:
        dflt = 150.0
    try:
        _, st = rules.pad_clearance_items(sexpr.parse_file(pcb), dflt, {"F.Cu": "F.Cu", "B.Cu": "B.Cu"}, 300)
        res[i] = st["pads_with_local_clearance"]
    except Exception as e:
        res[i] = "err " + str(e)[:40]
Path("runs/builder/e508/ringcheck.json").write_text(json.dumps(res, indent=1))
fired = {k: v for k, v in res.items() if isinstance(v, int) and v > 0}
print(len(res), "boards; fired:", json.dumps(fired))
print("74Logic:", {k: v for k, v in res.items() if "74Logic" in k})
