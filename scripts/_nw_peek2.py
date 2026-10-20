import json, os
from pathlib import Path
b = Path("runs/eval/fr-keepout@v34-e9-r1/dev-v2-rs/pcbench__4_digit_hex_display_4_digit_display/s0")
p = json.load(open(b / "routed.kicad_pro"))
ns = p["net_settings"]
print(list(ns), json.dumps(ns.get("netclass_assignments"))[:300], json.dumps(ns.get("netclass_patterns"))[:300])
print([ (c["name"], c.get("track_width")) for c in ns["classes"]])
P = Path("runs/eval/joint-search-v5-place-v2-rs-e9-pin34-r3/place-v2-rs")
l = sorted(os.listdir(P)); print(len(l), l[:3], sorted(os.listdir(P / l[0]))[:20])
