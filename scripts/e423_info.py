import json,re
from pathlib import Path
for n in ("kitspace_PSLab","ponchoeduciaaiot_ponchoeduciaaiot"):
    A=json.load(open("runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__%s.json"%n))
    print(A["routed"],A["input"])
    print([(o["net"],o["a"],o["b"],o["width"]) for o in A["list"] if o["net"] in("MICout","SDA","SCL","GND")][:6])
    d=json.load(open(Path(A["routed"]).with_suffix(".kicad_pro"))); ns=d["net_settings"]
    print([(c["name"],c.get("clearance"),c["track_width"]) for c in ns["classes"]]); print((ns.get("netclass_patterns") or [])[:4], list((ns.get("netclass_assignments") or {}).items())[:3])
    print(re.findall(r"\(pad_to_mask_clearance [\d.]+\)",Path(A["input"]).read_text(errors="replace"))[:1])
