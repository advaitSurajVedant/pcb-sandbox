"""pcb-0cxr step 3: add class order of every project file + uptime readings to result2.json, append README lines."""
import json
from pathlib import Path

O = Path("runs/builder/riser-width-screen")
r = json.loads((O / "result2.json").read_text())
order = {}
for f in sorted((O / "on2").rglob("*.kicad_pro")):
    d = json.loads(f.read_text())
    order[str(f.relative_to(O / "on2"))] = [c["name"] for c in d["net_settings"]["classes"]]
r["class_order_by_file"] = order
r["uptime_before_prep_1min_load"] = "0.16 (00:4x, /proc/loadavg 0.16 0.23 0.26)"
r["uptime_before_route"] = r["loadavg_before"]
r["uptime_after_route"] = r["loadavg_after"]
(O / "result2.json").write_text(json.dumps(r, indent=1))
w = r["widths"]
lines = [
    "",
    "## Step 3 (on2/, classes ordered Default, escape02, wide) - informational",
    f"WORD: {r['word']}: closed_strict {r['count']['closed_strict']}/37, open 49 -> {r['count']['open']}, "
    f"T2 {r['T2']:.4f}, T0 {r['T0']}, T1 {r['T1']}, T3 {r['T3']}, new types {r['new_types']}.",
    f"One 300 s route, wall {r['wall_s']} s, rc {r['rc']}, load before {r['loadavg_before']}.",
    f"T0 true this time: the project-file class order was the cause of step 2's flag, not copper.",
    f"Widths on the 33 nets: {w['on_33_nets_segments_by_width']}; board smallest {w['board_smallest']}.",
    "Consequence (fixed by the lead): PASS -> the human question on routing below a design's default width. No version.",
]
with open(O / "README.md", "a") as f:
    f.write("\n".join(lines) + "\n")
print(json.dumps({"order": order, "T0": r["T0"], "word": r["word"]}))
