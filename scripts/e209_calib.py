"""E209 step 2: room per cell edge from the designers' boards, and the P8000 offset check.
usage: e209_calib.py <dev-v2 board dir name>...   -> runs/builder/e209/<board>/calib.json, one line each."""
import json
import math
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, ".")
from router.core.plan import Grid, _autopsy, load_designer


def designer_counts(g, des):
    """wires of the designer crossing each cell edge, per layer: (cx[L,ny,nx-1], cy[L,ny-1,nx])"""
    cx = np.zeros(g.ex.shape, int)
    cy = np.zeros(g.ey.shape, int)
    c = g.cell
    for t in des["tracks"]:
        x1, y1, x2, y2, li = t[0], t[1], t[2], t[3], t[5]
        if li >= g.L:
            continue
        for (u1, v1, u2, v2, arr, vert) in ((x1, y1, x2, y2, cx, True), (y1, x1, y2, x2, cy, False)):
            # walk the grid lines between cell index a and b along axis u; v is the other axis
            a, b = (u1 - (g.x0 if vert else g.y0)) / c, (u2 - (g.x0 if vert else g.y0)) / c
            lo, hi = sorted((a, b))
            for k in range(int(math.floor(lo)) + 1, int(math.floor(hi)) + 1 if hi % 1 else int(hi)):
                if not lo < k <= hi:
                    continue
                f = (k - a) / (b - a) if b != a else 0
                v = v1 + (v2 - v1) * f
                j = int((v - (g.y0 if vert else g.x0)) / c)
                if vert:
                    if 0 <= j < g.ny and 0 < k <= g.nx - 1:
                        arr[li, j, k - 1] += 1
                else:
                    if 0 <= j < g.nx and 0 < k <= g.ny - 1:
                        arr[li, k - 1, j] += 1
    return cx, cy


def offset_check(A, inp, raw):
    pi = np.array([[p[0], p[1]] for p in A.parse_board(Path(inp))["pads"]])
    pr = np.array([[p[0], p[1]] for p in raw["pads"]])
    if not len(pi) or not len(pr):
        return {}
    ex = float((np.abs(pi[:, None, :] - pr[None, :, :]).max(2).min(1) < 0.02).mean()) if len(pi) * len(pr) < 4e7 else None
    # nearest raw pad per input pad (rough): median offset
    d = []
    for p in pi[:: max(len(pi) // 300, 1)]:
        k = np.abs(pr - p).sum(1).argmin()
        d.append(pr[k] - p)
    d = np.array(d)
    return {"pads_in": len(pi), "pads_raw": len(pr), "exact_match_share": ex,
            "median_offset": [round(float(np.median(d[:, 0])), 3), round(float(np.median(d[:, 1])), 3)]}


def main():
    A = _autopsy()
    for name in sys.argv[1:]:
        d = Path("runs/suites/dev-v2") / name
        raw = Path("runs/fixtures") / name.replace("pcbench__", "") / "raw.kicad_pcb"
        b = A.parse_board(d / "input.kicad_pcb")
        rules = A.board_rules(d / "input.kicad_pcb")
        g = Grid(b, rules, util=1.0)           # ex/ey = raw lanes at 100% use
        des = load_designer(A, raw, Path("runs/builder/e209") / name)
        cx, cy = designer_counts(g, des)
        raw_x, raw_y = g.ex, g.ey
        pc = np.zeros((g.ny, g.nx), bool)       # cells with a pad, and their neighbours: the ribbon fans out there
        for p in b["pads"]:
            i, j = g.cell_of(p[0], p[1])
            pc[max(j - 1, 0):j + 2, max(i - 1, 0):i + 2] = True
        pex = ~(pc[:, :-1] | pc[:, 1:])[None].repeat(g.L, 0)
        pey = ~(pc[:-1, :] | pc[1:, :])[None].repeat(g.L, 0)
        m = np.concatenate([((cx > 0) & pex).ravel(), ((cy > 0) & pey).ravel()])   # mid-route edges only
        need = np.concatenate([cx.ravel(), cy.ravel()])[m]
        have = np.concatenate([raw_x.ravel(), raw_y.ravel()])[m]
        ratio = np.where(have > 0, need / np.maximum(have, 1), 9.0)
        res = {"board": name, "edges_with_designer_wire": int(m.sum()), "designer_max_per_edge": int(need.max()),
               "util_for_share": {str(s): round(float(np.quantile(ratio, s)), 3) for s in (0.8, 0.9, 0.95, 0.99)},
               "share_ok_at": {str(u): round(float((np.floor(have * u) >= need).mean()), 3) for u in (0.45, 0.6, 0.75, 0.9, 1.0)},
               "edges_blocked_for_designer_wire": int((have == 0).sum()),
               "offset": offset_check(A, d / "input.kicad_pcb", des)}
        out = Path("runs/builder/e209") / name
        out.mkdir(parents=True, exist_ok=True)
        (out / "calib.json").write_text(json.dumps(res))
        print(json.dumps(res))


main()
