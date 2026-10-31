import json, sys
from pathlib import Path
sys.path.insert(0, ".")
sp = json.load(open("runs/builder/e076/splits.json"))
names = [n for k in ("train", "val") for n in sp[k] if Path("runs/fixtures/%s/raw.kicad_pcb" % n).exists() and (Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb").exists()]
print(len(names))
import re
sz = sorted((((Path.home() / "pcb-data/pcbench" / n / "unrouted.kicad_pcb").stat().st_size), n) for n in names)
print([n for s, n in sz[len(sz)//2:len(sz)//2+40:6]])
