"""pcb-fpxu step 7 diag: why pad-to-pad stubs fail. Usage: lanes_diag.py <board id>. Prints one JSON line."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import scripts.lanes_trial as T  # noqa: E402
from router.fr_keepout import groups, coarse_grid, plan_input, corridors, lanes as L  # noqa: E402

bid = sys.argv[1]
src = T._wd(bid) / "bare.kicad_pcb"
req = plan_input.required_path("pcbench__" + src.parent.name) or plan_input.required_path(src.parent.name)
d = plan_input.load(src, req)
pitch = d["width"] + d["clearance"]
gs = groups.find_groups(d["conns"], pitch, reach_pitches=4.0, strict=True)
grid = coarse_grid.CoarseGrid(d["bbox"], 4 * pitch, pitch, ["F.Cu", "B.Cu"])
grid.add_board(d, ["F.Cu", "B.Cu"])
r = corridors.place_corridors(gs, grid, {"pitch": pitch}, d["conns"])
by_id = {c["id"]: c for c in d["conns"]}
ck = L.Checker(d)
cnt = {"pad_layer": 0, "head": 0, "tail": 0, "ok": 0}
far = []
for p in r["placed"]:
    g = gs[p["group"]]
    pts = [T.side_mid(grid, k) for k in reversed(p["sides"])]
    for cid in g["conns"]:
        c = by_id[cid]
        if not (L._pad_on_layer(ck, c["a"], p["layer"]) and L._pad_on_layer(ck, c["b"], p["layer"])):
            cnt["pad_layer"] += 1
            continue
        # distance from nearest pad to nearest corridor point
        far.append(round(min(((q[0] - c[k][0]) ** 2 + (q[1] - c[k][1]) ** 2) ** 0.5 for q in pts for k in "ab"), 1))
        cnt["ok"] += 1
cnt["pad_to_corridor_mm"] = sorted(far)[:: max(1, len(far) // 8)]
cnt["pitch"] = round(pitch, 3)
print(json.dumps(cnt))
