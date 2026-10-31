import sys, json
sys.path.insert(0, ".")
from pathlib import Path
from router import e292_launch as L
for d in sorted(Path("runs/builder/e292/dry/LiPoSensor_lipo_sensor").iterdir()):
    r = json.load(open(d / "row.json"))
    r.update(L.label(d / "placed.kicad_pcb", d / "routed.kicad_pcb"))
    r["status"] = "ok"
    json.dump(r, open(d / "row.json", "w"))
    print(json.dumps(dict((k, r.get(k)) for k in ("i", "opens", "classes", "shorts", "drc_errors", "T0", "T2", "vias"))))
