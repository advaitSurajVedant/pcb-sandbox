# FROZEN COPY of the input conversion of the placement suite place-v1 (eval/suites/place-v1.json).
# Source: router/place/make_input.py at commit 4e8428fff68d6096896ed0fce93cd8f1cb537dfa
# Source sha256: 6c5e7f8af13d78dc7a3a3595493a49d610cc84da8ecbce86ad1bac2f3926f073
# Written by eval/make_place_v1.py, never edited by hand: below the marker line this file is the source,
# byte for byte (eval/tests/test_place_v1.py checks the hash). A changed conversion is a new suite release.
# CLI of the copy: python3 -m eval.place_v1_make_input <unrouted.kicad_pcb> <out_dir>
# ---- frozen source below this line ----
"""Placement-suite conversion (docs/PCB_END_TO_END.md section 4): a board in, reference + fixed.json + input out.

    reference.kicad_pcb = the board loaded and saved by pcbnew 9.0.8 (ADR-0002), the human placement, unrouted
    fixed.json          = locked parts, connectors, mounting holes, fiducials, padless parts, each with a reason
    input.kicad_pcb     = the reference with every free footprint in rows below the outline, in reference order,
                          spaced by courtyard (a part without one: its pads' box), rotation 0, side unchanged

CLI: python3 -m router.place.make_input <unrouted.kicad_pcb> <out_dir>   (prints one JSON line)
pcbnew runs in a subprocess of the system Python, as in eval/kicad_py.py. Units: mm.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

KICAD_PYTHON = "/usr/bin/python3"
KICAD_VERSION = "9.0.8"
ROW_GAP_MM = 1.0  # between courtyards, both ways
BELOW_OUTLINE_MM = 5.0  # between the outline and the first row
MIN_ROW_WIDTH_MM = 60.0

_CONN_REF = re.compile(r"^(J|P|CN|CON|X)\d*$", re.I)
_CONN_NAME = re.compile(r"Connector|Conn_|USB|PinHeader|PinSocket|TerminalBlock|Jack|Header", re.I)
_HOLE_REF = re.compile(r"^(H|MH|FID)\d*$", re.I)
_HOLE_NAME = re.compile(r"MountingHole|Fiducial", re.I)


def classify(ref: str, fpid: str, locked: bool, n_pads: int) -> str | None:
    """The reason a footprint is fixed, or None when it is free (section 4 step 3)."""
    if locked:
        return "locked in the original"
    if _CONN_REF.match(ref) or _CONN_NAME.search(fpid):
        return "connector"
    if _HOLE_REF.match(ref) or _HOLE_NAME.search(fpid):
        return "mounting hole or fiducial"
    if n_pads == 0:
        return "no pads"
    return None


def natural_key(ref: str):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", ref)]


def pack_rows(boxes: list[tuple[float, float]], x0: float, y0: float, width: float, gap: float = ROW_GAP_MM):
    """Left-to-right rows of (w, h) boxes in the given order; returns each box's top-left corner."""
    out, x, y, rh = [], x0, y0, 0.0
    for w, h in boxes:
        if x > x0 and x + w > x0 + width:
            x, y, rh = x0, y + rh + gap, 0.0
        out.append((x, y))
        x += w + gap
        rh = max(rh, h)
    return out


_SCRIPT = r'''
import json, sys
import pcbnew
want, op, args = sys.argv[1], sys.argv[2], sys.argv[3:]
if pcbnew.Version().split("+")[0] != want:
    print(json.dumps({"ok": False, "error": "pcbnew version " + pcbnew.Version()})); sys.exit(2)
MM = 1e6
b = pcbnew.LoadBoard(args[0])

def box(fp):
    """Courtyard box of the footprint's own side, else its pads' box; nm (x0, y0, x1, y1)."""
    cy = fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd)
    if cy.OutlineCount() > 0:
        r = cy.BBox()
    else:
        r = None
        for p in fp.Pads():
            q = p.GetBoundingBox()
            if r is None:
                r = pcbnew.BOX2I(q.GetOrigin(), q.GetSize())
            else:
                r.Merge(q)
        if r is None:
            r = fp.GetBoundingBox(False)
    return r.GetX(), r.GetY(), r.GetRight(), r.GetBottom()

if op == "info":
    fps = [{"uuid": fp.m_Uuid.AsString(), "ref": fp.GetReference(), "fpid": str(fp.GetFPID().GetUniStringLibId()),
            "locked": bool(fp.IsLocked()), "pads": len(fp.Pads()), "flipped": bool(fp.IsFlipped())}
           for fp in b.GetFootprints()]
    e = b.GetBoardEdgesBoundingBox()
    print(json.dumps({"ok": True, "footprints": fps,
                      "outline": [e.GetX() / MM, e.GetY() / MM, e.GetRight() / MM, e.GetBottom() / MM],
                      "layers": b.GetCopperLayerCount()}))
elif op == "resave":
    print(json.dumps({"ok": bool(pcbnew.SaveBoard(args[1], b))}))
elif op == "move":
    free = json.loads(open(args[2]).read())  # {"refs": [ordered uuids], "x0", "y0", "width", "gap"}
    by = {fp.m_Uuid.AsString(): fp for fp in b.GetFootprints()}
    fps = [by[u] for u in free["refs"]]
    for fp in fps:
        fp.SetOrientationDegrees(0)
    boxes = [box(fp) for fp in fps]
    x0, y0, width, gap = (int(free[k] * MM) for k in ("x0", "y0", "width", "gap"))
    x, y, rh = x0, y0, 0
    for fp, (bx0, by0, bx1, by1) in zip(fps, boxes):
        w, h = bx1 - bx0, by1 - by0
        if x > x0 and x + w > x0 + width:
            x, y, rh = x0, y + rh + gap, 0
        pos = fp.GetPosition()
        fp.SetPosition(pcbnew.VECTOR2I(pos.x + (x - bx0), pos.y + (y - by0)))
        x += w + gap
        rh = max(rh, h)
    print(json.dumps({"ok": bool(pcbnew.SaveBoard(args[1], b)), "rows_bottom": (y + rh) / MM}))
else:
    print(json.dumps({"ok": False, "error": "unknown op " + op}))
'''


class MakeInputError(RuntimeError):
    pass


def _pcbnew(op: str, *args, timeout: float = 300.0) -> dict:
    cmd = [KICAD_PYTHON, "-c", _SCRIPT, KICAD_VERSION, op, *map(str, args)]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as e:
        raise MakeInputError(f"{op}: timeout") from e
    lines = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
    res = json.loads(lines[-1]) if lines else {"ok": False, "error": (p.stderr or "no output")[-300:]}
    if p.returncode != 0 or not res.get("ok"):
        raise MakeInputError(f"{op}: {res.get('error', p.returncode)}")
    return res


def convert(unrouted: str | Path, out_dir: str | Path) -> dict:
    """Write reference.kicad_pcb, fixed.json and input.kicad_pcb into out_dir; return a summary."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    ref_p, in_p = out / "reference.kicad_pcb", out / "input.kicad_pcb"
    _pcbnew("resave", unrouted, ref_p)
    info = _pcbnew("info", ref_p)
    uuids = [f["uuid"] for f in info["footprints"]]
    if len(set(uuids)) != len(uuids):
        raise MakeInputError("duplicate footprint uuids: P0 pairs parts by uuid")
    fixed, free = [], []
    for f in info["footprints"]:
        why = classify(f["ref"], f["fpid"], f["locked"], f["pads"])
        (fixed if why else free).append({**f, "reason": why} if why else f)
    free.sort(key=lambda f: natural_key(f["ref"]))
    x0, y0, x1, y1 = info["outline"]
    plan = {"refs": [f["uuid"] for f in free], "x0": x0, "y0": y1 + BELOW_OUTLINE_MM,
            "width": max(x1 - x0, MIN_ROW_WIDTH_MM), "gap": ROW_GAP_MM}
    plan_p = out / ".plan.json"
    plan_p.write_text(json.dumps(plan))
    try:
        _pcbnew("move", ref_p, in_p, plan_p)
    finally:
        plan_p.unlink(missing_ok=True)
    (out / "fixed.json").write_text(json.dumps(
        {"fixed": [{"uuid": f["uuid"], "ref": f["ref"], "footprint": f["fpid"], "reason": f["reason"]} for f in fixed],
         "free": [{"uuid": f["uuid"], "ref": f["ref"]} for f in free]}, indent=1))
    return {"free": len(free), "fixed": len(fixed), "layers": info["layers"], "outline": info["outline"]}


if __name__ == "__main__":
    print(json.dumps(convert(sys.argv[1], sys.argv[2])))
