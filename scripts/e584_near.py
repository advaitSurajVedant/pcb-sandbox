"""E584 item 4: exg-u1-near = state0 placer re-run with U1 fixed at the designer's rotation/side, at the nearest
legal spot to the designer's U1 (rings of 0.25 mm up to 3 mm). Cheap screen first (input board with U1 moved: any
P0 reason naming U1), placer only for the first spot that passes. Output runs/e584/arms/exg-u1-near, arms_near.json."""
import json, math, sys
from pathlib import Path
sys.path.insert(0, ".")
sys.path.insert(0, "scripts")
import e584_build as B

S = B.V / B.EXG / "place"
dx0, dy0, _, _ = B.pose((Path("data/boards/placement") / B.EXG / "reference.kicad_pcb").read_text(), "U1")
ox, oy, orot, _ = B.pose((S.parent / "placed.kicad_pcb").read_text(), "U1")
drot = B.pose((Path("data/boards/placement") / B.EXG / "reference.kicad_pcb").read_text(), "U1")[2]
steps = sorted({(a * 0.25, b * 0.25) for a in range(-12, 13) for b in range(-12, 13)},
               key=lambda t: (t[0] ** 2 + t[1] ** 2, t))
steps = [t for t in steps if math.hypot(*t) <= 3.0 + 1e-9]
inp_text = (S / "input.kicad_pcb").read_text()
cur = B.pose(inp_text, "U1")
from eval import placement
tmp = Path("runs/e584/near_screen.kicad_pcb")
tested = 0
hit = None
for nd in steps:
    t, _ = B.set_at(inp_text, "U1", dx0 + nd[0], dy0 + nd[1], (drot - cur[2]) % 360)
    tmp.write_text(t)
    B.copy_side(S / "input", tmp.with_suffix(""))
    r = placement.check(S / "input.kicad_pcb", tmp, S / "fixed.json")
    tested += 1
    bad = [x for x in r["reasons"] if "U1 " in str(x) or str(x).startswith("U1")]
    if not bad:
        hit = nd
        break
res = {"tested": tested, "designer_U1": [dx0, dy0, drot], "ours_U1": [ox, oy, orot]}
if hit is None:
    res["result"] = "VOID: no U1 spot within 3 mm clears P0"
else:
    # build via build_exg with the designer pose + nudge, placer state0
    d, info, inp, fixed = B.build_exg("exg-u1-near", "des", hit)
    pl = d / "placed.kicad_pcb"
    res.update(nudge=hit, dist_mm=round(math.hypot(*hit), 3), build=info,
               p0=B.p0(inp, pl, fixed) if pl.is_file() else None)
Path("runs/e584/arms_near.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res)[:1500])
