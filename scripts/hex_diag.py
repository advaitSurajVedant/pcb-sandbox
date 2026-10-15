"""pcb-fpxu step 5: why do few groups place on a board? Prints capacity histogram and group sizes (<=12 lines)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import groups, coarse_grid, plan_input, corridors  # noqa: E402
from router.learn.label_boards import fixture_path  # noqa: E402

bid = sys.argv[1] if len(sys.argv) > 1 else "4_digit_hex_display_4_digit_display"
p = fixture_path(bid)
req = plan_input.required_path("pcbench__" + bid) or plan_input.required_path(bid)
d = plan_input.load(p, req)
if "--bare" in sys.argv:
    d["segments"] = []
pitch = d["width"] + d["clearance"]
gs = groups.find_groups(d["conns"], pitch, reach_pitches=4.0, strict=True)
g = coarse_grid.CoarseGrid(d["bbox"], 4 * pitch, pitch, ["F.Cu", "B.Cu"])
g.add_board(d, ["F.Cu", "B.Cu"])
caps = []
for l in g.layers:
    for ix in range(g.nx):
        for iy in range(g.ny):
            for k in "hv":
                caps.append(g.capacity(k, l, ix, iy))
print("pitch", round(pitch, 3), "cell", round(4 * pitch, 2), "bbox", [round(v, 1) for v in d["bbox"]], "grid", g.nx, g.ny)
print("cap hist", {c: caps.count(c) for c in sorted(set(caps))})
print("group sizes", sorted(len(x["conns"]) for x in gs))
print("obstacles", len(d["obstacles"]), "segs", len(d.get("segments", ())), "keepouts", len(d.get("keepouts", ())),
      "edges", len(d.get("edges", ())))
r = corridors.place_corridors(gs, g, {"pitch": pitch}, d["conns"])
print("placed", len(r["placed"]), "left", len(r["left"]))
