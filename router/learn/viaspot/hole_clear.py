"""E571: drilled-hole clearance for the maze finisher's grid. A hole (pad drill, slot, NPTH) keeps
max(board hole_clearance, the pad's own clearance) between its edge and any copper of another net.
Values come from the board files, never a fixed default (0.25 mm only when the project file has none)."""
from __future__ import annotations

import json
import math
from pathlib import Path


def board_hole_clearance(inp) -> float:
    p = Path(inp).with_suffix(".kicad_pro")
    try:
        return float(json.loads(p.read_text())["board"]["design_settings"]["rules"]["min_hole_clearance"])
    except Exception:  # noqa: BLE001
        return 0.25


def holes(A, text: str, board_clr: float):
    """[(x, y, long_len, short_dia, angle_deg, clearance, net_name_or_None)] for every pad with a drill; A = autopsy module."""
    tree = A.sexpr(text)
    out = []
    for node in tree:
        if not (isinstance(node, list) and node and node[0] in ("footprint", "module")):
            continue
        at = A.child(node, "at") or ["at", 0, 0]
        fx, fy = float(at[1]), float(at[2])
        fa = float(at[3]) if len(at) > 3 else 0.0
        for pad in A.children(node, "pad"):
            dr = A.child(pad, "drill")
            if not dr:
                continue
            nums = [float(v) for v in dr[1:] if not isinstance(v, list) and str(v) != "oval"]
            if not nums or max(nums) <= 0:
                continue
            pat = A.child(pad, "at") or ["at", 0, 0]
            dx, dy = A.rot(float(pat[1]), float(pat[2]), fa)
            ang = float(pat[3]) if len(pat) > 3 else fa
            dw, dh = nums[0], nums[1] if len(nums) > 1 else nums[0]
            if dh > dw:   # long axis is y before rotation
                dw, dh, ang = dh, dw, ang + 90.0
            cl = A.child(pad, "clearance")
            loc = float(cl[1]) if cl else 0.0
            net = A.child(pad, "net")
            out.append((fx + dx, fy + dy, dw, dh, ang, max(board_clr, loc), str(net[-1]) if net and len(net) > 1 else None))
    return out


def paint(gr, holes_, wire_w: float, via: float, net_idx: dict):
    """Block cells within clearance + half wire width (copper layers) / + half via (via grid) of each hole."""
    for x, y, long_, short, ang, clr, net in holes_:
        k = net_idx.get(net, -1) if net else -1
        a = math.radians(ang)
        half = (long_ - short) / 2.0
        ex, ey = half * math.cos(a), -half * math.sin(a)
        for grids, r in (([gr.full[L] for L in range(gr.nl)], short / 2 + clr + wire_w / 2), ([gr.vfull], short / 2 + clr + via / 2)):
            if half > 1e-6:
                gr._capsule(grids, k, x - ex, y - ey, x + ex, y + ey, r)
            else:
                gr._disk(grids, k, x, y, r)
