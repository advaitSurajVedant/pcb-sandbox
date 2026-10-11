"""Grid-packing baseline placer (docs/PCB_END_TO_END.md section 4, Baselines: the floor). Part of placement scorer
p1 (eval/PROTOCOL.md section 11): with the pinned inner router it is the first champion of place-v1.

  uv run python -m eval.grid_pack INPUT.kicad_pcb FIXED.json OUT.kicad_pcb

The free parts go in rows inside the outline, in reference order, ignoring connectivity:
- Order: natural order of the reference (C1, C2, C10, R1, ...); one sequence for both sides. Rotation and side stay
  as in the input.
- A part's extent is P0's (eval.placement, ADR-0007): its courtyard on its own side, or its pad box; the packer
  uses the bounding box of that extent. A part with no extent keeps its input position.
- Rows run left to right from the top-left of the board area's bounding box. A part takes the first position at or
  after the cursor where its box, grown by EDGE_MM, lies inside the board area (outline minus cutouts), touches no
  keep-out that forbids footprints on its side, and stays GAP_MM clear of every box already there: fixed parts and
  placed parts on the same side, and on either side when one of the two has a drilled pad (a through-hole part
  occupies both sides). A row that is full for the part starts the next one below it.
- First fit (the human's answer to comms/rfc/2026-10-09-grid-packing-no-fit.md, option B): a part that finds no
  position at or after the cursor takes the first free position when the rows are scanned again from the top-left.
  The second scan is the same scan (same boxes, gaps and order of positions) started at the top-left corner with
  an empty cursor, so its rows are PITCH_MM apart; its position can lie anywhere on the board. Only such a part
  fills a hole out of order; they are listed in "second_scan".
- The cursor stays where it was after such a part (the lead's reading, pcb-n03 step 2c-2a): the next part tries at
  or after the cursor first. A board on which no part needs the second scan gets the positions of the strict rule
  ("the cursor never goes back"), which this rule replaced.
- If the second scan finds no position either, the rows do not fit: no board is written and the result is
  {"status": "no fit"}, which the suite runner counts as a P0 failure. "No position" means none on the two scans.
The board is loaded and saved with pcbnew (eval.kicad_py's interpreter); only free footprints move.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

from . import placement
from .kicad_py import KICAD_PYTHON, KICAD_VERSION

GAP_MM = 0.5    # between two boxes
EDGE_MM = 0.5   # between a box and the edge of the board area
PITCH_MM = 0.5  # scan step where the outline or a keep-out blocks a position
CAP_S = 300.0
PARAMS = {"gap_mm": GAP_MM, "edge_mm": EDGE_MM, "pitch_mm": PITCH_MM, "order": "natural reference"}

_PACK = r'''
import re
out_path, GAP, EDGE, PITCH = sys.argv[5], float(sys.argv[6]), float(sys.argv[7]), float(sys.argv[8])
MM = 1e6
EPS = 1e-6

def stop(code, **kw):
    print(json.dumps(kw)); sys.exit(code)

area = P.SHAPE_POLY_SET()
if not (b.GetBoardPolygonOutlines(area) and area.OutlineCount() > 0):
    stop(4, ok=False, status="no fit", error="no board area (outline does not close)", placed=0)
fps = list(b.GetFootprints())

def drilled(fp):
    return any(p.GetAttribute() in (P.PAD_ATTRIB_PTH, P.PAD_ATTRIB_NPTH) for p in fp.Pads())

def box_mm(q):
    return (q.GetX() / MM, q.GetY() / MM, q.GetRight() / MM, q.GetBottom() / MM)

def rect_poly(r, grow=0.0):
    s = P.SHAPE_POLY_SET()
    s.NewOutline()
    x0, y0, x1, y1 = [int(round(v * MM)) for v in (r[0] - grow, r[1] - grow, r[2] + grow, r[3] + grow)]
    for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        s.Append(x, y)
    return s

def key(fp):
    m = re.match(r"([^0-9]*)([0-9]*)(.*)", fp.GetReference())
    return (m.group(1), int(m.group(2)) if m.group(2) else -1, m.group(3), fp.m_Uuid.AsString())

blockers, todo, skipped = [], [], []   # blockers: (box, side, drilled)
for fp in fps:
    u = fp.m_Uuid.AsString()
    poly, kind = shape(fp)
    if u in free:
        if poly is None:
            skipped.append(fp.GetReference())
        else:
            todo.append((fp, box_mm(poly.BBox())))
    elif poly is not None:
        blockers.append((box_mm(poly.BBox()), fp.IsFlipped(), drilled(fp)))
keeps = []
for z in list(b.Zones()) + [z for fp in fps if fp.m_Uuid.AsString() not in free for z in fp.Zones()]:
    if z.GetIsRuleArea() and z.GetDoNotAllowFootprints():
        keeps.append((box_mm(z.GetBoundingBox()), z))
todo.sort(key=lambda t: key(t[0]))

def clash(r, side, dr):
    """The blocker's right edge if r comes within GAP of a box that shares its side (or either is drilled)."""
    best = None
    for (q, s2, d2) in blockers:
        if (s2 == side or dr or d2) and r[0] < q[2] + GAP - EPS and q[0] < r[2] + GAP - EPS \
                and r[1] < q[3] + GAP - EPS and q[1] < r[3] + GAP - EPS:
            best = q[2] if best is None else max(best, q[2])
    return best

def legal(r, fp):
    p = rect_poly(r, EDGE)
    t = P.SHAPE_POLY_SET()
    t.Append(p)
    t.BooleanSubtract(area)
    if t.OutlineCount() and t.Area() / NM2 > tol:
        return False
    for (q, z) in keeps:
        if z.IsOnLayer(fp.GetLayer()) and r[0] < q[2] and q[0] < r[2] and r[1] < q[3] and q[1] < r[3] \
                and inter(rect_poly(r), z.Outline()) > tol:
            return False
    return True

ab = box_mm(area.BBox())
X0, Y0, X1, Y1 = ab[0] + EDGE, ab[1] + EDGE, ab[2] - EDGE, ab[3] - EDGE

def scan(fp, w, h, side, dr, cx, cy, row_h, rows):
    """The first position in the rows from the cursor (cx, cy) on: (spot or None, cy, row_h, rows) as the scan
    left them. A row with no position for the part ends: the next one starts below it."""
    spot = None
    while spot is None and cy + h <= Y1 + EPS:
        x = cx
        while x + w <= X1 + EPS:
            r = (x, cy, x + w, cy + h)
            edge = clash(r, side, dr)
            if edge is not None:
                x = max(x + EPS, edge + GAP)
            elif not legal(r, fp):
                x += PITCH
            else:
                spot = r
                break
        if spot is None:   # the row is full for this part: the next row starts below it
            cy += (row_h + GAP) if row_h > 0 else PITCH
            cx, row_h, rows = X0, 0.0, rows + 1
    return spot, cy, row_h, rows

cx, cy, row_h, rows, done, spots, second = X0, Y0, 0.0, 1, 0, [], []
for fp, r0 in todo:
    w, h = r0[2] - r0[0], r0[3] - r0[1]
    side, dr = fp.IsFlipped(), drilled(fp)
    spot, ny, nh, nrows = scan(fp, w, h, side, dr, cx, cy, row_h, rows)
    if spot is not None:
        cx, cy, row_h, rows = spot[2] + GAP, ny, max(nh, h), nrows
    else:   # first fit: the rows again from the top-left; the cursor stays where it was
        spot = scan(fp, w, h, side, dr, X0, Y0, 0.0, 0)[0]
        if spot is None:
            stop(4, ok=False, status="no fit", error="rows do not fit", placed=done, free=len(todo),
                 first_unplaced=fp.GetReference(), size_mm=[round(w, 3), round(h, 3)], rows=rows,
                 area_box=[round(v, 3) for v in ab], second_scan=second, cursor=[round(cx, 4), round(cy, 4)],
                 spots=spots)
        second.append(fp.GetReference())
    fp.Move(P.VECTOR2I(int(round((spot[0] - r0[0]) * MM)), int(round((spot[1] - r0[1]) * MM))))
    blockers.append((spot, side, dr))
    spots.append([fp.GetReference(), round(spot[0], 4), round(spot[1], 4), "B" if side else "F"])
    done += 1
try:
    saved = bool(P.SaveBoard(out_path, b, True))
except TypeError:
    saved = bool(P.SaveBoard(out_path, b))
stop(0 if saved else 5, ok=saved, status="ok" if saved else "error", error=None if saved else "SaveBoard failed",
     placed=done, free=len(todo), rows=rows, no_extent=skipped, second_scan=second,
     cursor=[round(cx, 4), round(cy, 4)], spots=spots)
'''


def pack(input_board, fixed, out_board, timeout: float = CAP_S) -> dict:
    """{"status": "ok" | "no fit" | "timeout" | "error", "wall_s", "placed": Path or None, "detail": {...}}."""
    inp, out = Path(input_board).resolve(), Path(out_board).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    tree = placement.sexpr.parse_file(inp)
    fixed_u = placement.load_fixed(fixed)
    free = sorted(u for u in map(placement.fp_uuid, placement.footprints(tree)) if u and u not in fixed_u)
    fpath = out.with_name(out.stem + ".free.json")
    fpath.write_text(json.dumps(free))
    cmd = [KICAD_PYTHON, "-c", placement._GEOM_HEAD + _PACK, KICAD_VERSION, str(inp), str(fpath),
           repr(placement.AREA_TOL_MM2), str(out), repr(GAP_MM), repr(EDGE_MM), repr(PITCH_MM)]
    t0 = time.monotonic()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        out.unlink(missing_ok=True)
        return {"status": "timeout", "wall_s": round(time.monotonic() - t0, 3), "placed": None, "detail": {}}
    wall = round(time.monotonic() - t0, 3)
    lines = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
    det = json.loads(lines[-1]) if lines else {"error": (p.stderr or "no output")[-300:]}
    status = det.get("status") or "error"
    if status == "ok" and (p.returncode != 0 or not out.is_file()):
        status = "error"
    if status != "ok":
        out.unlink(missing_ok=True)
    return {"status": status, "wall_s": wall, "placed": out if status == "ok" else None, "detail": det}


def main(argv=None) -> int:
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) != 3:
        print("usage: python -m eval.grid_pack INPUT.kicad_pcb FIXED.json OUT.kicad_pcb")
        return 2
    r = pack(a[0], a[1], a[2])
    print(json.dumps({"status": r["status"], "wall_s": r["wall_s"], **{k: v for k, v in r["detail"].items()
                                                                      if k not in ("ok", "status", "spots")}})[:2000])
    return 0 if r["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
