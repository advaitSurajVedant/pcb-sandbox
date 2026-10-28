"""E197 per-run numbers (run with /usr/bin/python3: pcbnew). usage: e197_one.py <routed.kicad_pcb> <stubs_raw.json> <out.json>
Out: stubs_kept (stub segments still present as copper), vias_near_long_row_pins (vias within 1 mm of a long-row pad, same net),
length_stubbed_nets_mm (track length of nets that have a stub), straight_share (first mm leaves within 20 deg of perpendicular)."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import e197_measure as M  # noqa: E402

routed, raw, out = sys.argv[1:4]
rep = json.load(open(raw))
tr, vias = M.load(routed)
rows, tot = M.measure(rep["rows"], tr, vias)
nets = {p["net"] for r in rep["rows"] for p in r["pads"]}
length = sum(math.hypot(s[0] - s[2], s[1] - s[3]) for s in tr if s[4] in nets)
res = dict(vias_near_long_row_pins=tot["via_near"], pads=tot["pads"], wired=tot["wired"], straight=tot["straight"],
           straight_share=round(tot["straight"] / max(tot["wired"], 1), 3), length_stubbed_nets_mm=round(length, 1),
           vias_total=len(vias))
Path(out).write_text(json.dumps(res))
print(json.dumps(res))
