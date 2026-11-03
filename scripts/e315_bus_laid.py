import importlib.util, json, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec); sys.modules["autopsy"] = ap; spec.loader.exec_module(ap)
src = "runs/builder/e315/L/input.kicad_pcb"
bi = ap.parse_board(Path(src))
bs = ap.find_bundles(bi, src, ap.ratsnest(bi, max_pads=5000))
bus = set()
for b in bs:
    bus.update(b.get("nets", []))
j = json.loads(open("runs/builder/e315/L/lay.out").read().strip().splitlines()[-1])
laid = {l["net"] for l in j["lanes"]}
print(json.dumps(dict(bus_nets=len(bus), bus_laid=len(bus & laid), lanes=len(laid))))
