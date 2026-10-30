"""E236 (default off): calibrated room model for the planner on P8000's PA region + fit test.
Builds on router/e235_job.py. Capacity: lanes per cell edge = floor(free centerline span / pitch)+1 per layer (util 1.0);
edges in pin cells (+-1) of the 24 nets are exempt in the fit test (as plan_bundles does).
usage: e236_job.py [--cell 2.5]   (fit only)"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "router"))
import e235_job as E  # noqa: E402


def calibrate(g):
    k, res = g.k, g.res
    L = g.L
    ex = np.zeros((L, g.ny, max(g.nx - 1, 0)), int)
    ey = np.zeros((L, max(g.ny - 1, 0), g.nx), int)
    for li in range(L):
        f = g.free[li]
        for i in range(g.nx - 1):
            n = (f[:, (i + 1) * k - 1] & f[:, (i + 1) * k]).reshape(g.ny, k).sum(1)
            ex[li, :, i] = np.where(n > 0, ((n - 1) * res / g.pitch).astype(int) + 1, 0)
        for j in range(g.ny - 1):
            n = (f[(j + 1) * k - 1, :] & f[(j + 1) * k, :]).reshape(g.nx, k).sum(1)
            ey[li, j, :] = np.where(n > 0, ((n - 1) * res / g.pitch).astype(int) + 1, 0)
    g.ex, g.ey = ex, ey
    g._via_caps()


def fit(cell, calib=True):
    from router.core import plan as P
    A = P._autopsy()
    inp = E.H_DIR / "input.kicad_pcb"
    b = A.parse_board(inp)
    rules = A.board_rules(inp)
    cj = json.load(open(E.H_DIR / "copy.json"))
    keep = set(cj["swap_nets"]) | set(cj["dropped_nets"])
    g = P.Grid(b, rules, cell=cell, util=1.0)
    E.see_copper(g, b, rules, keep)
    if calib:
        calibrate(g)
    d = P.load_designer(A, ROOT / "runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb", ROOT / "runs/builder/e236/tmp")
    ux, uy = np.zeros_like(g.ex), np.zeros_like(g.ey)
    for t in d["tracks"]:
        if d["nets"][t[6]] not in keep:
            continue
        x1, y1, x2, y2, li = t[0], t[1], t[2], t[3], t[5]
        for vert in (True, False):
            if vert:
                ax, ay, bx, by, org, org2, n2, n1 = x1, y1, x2, y2, g.x0, g.y0, g.ny, g.nx - 1
            else:
                ax, ay, bx, by, org, org2, n2, n1 = y1, x1, y2, x2, g.y0, g.x0, g.nx, g.ny - 1
            lo, hi = sorted((ax, bx))
            if bx == ax:
                continue
            for i in range(max(int((lo - org) / cell), 0), min(int((hi - org) / cell), n1)):
                c = org + (i + 1) * cell
                if lo < c <= hi:
                    jj = int((ay + (by - ay) * (c - ax) / (bx - ax) - org2) / cell)
                    if 0 <= jj < n2:
                        if vert:
                            ux[li, jj, i] += 1
                        else:
                            uy[li, i, jj] += 1
    exm, eym = np.zeros(g.ex.shape[1:], bool), np.zeros(g.ey.shape[1:], bool)
    for p in b["pads"]:
        if b["nets"][p[7]] in keep:
            i, j = g.cell_of(p[0], p[1])
            for di in range(-1, 2):
                for dj in range(-1, 2):
                    ii, jj = i + di, j + dj
                    if 0 <= jj < g.ny:
                        for q in (ii, ii - 1):
                            if 0 <= q < g.nx - 1:
                                exm[jj, q] = True
                    if 0 <= ii < g.nx:
                        for q in (jj, jj - 1):
                            if 0 <= q < g.ny - 1:
                                eym[q, ii] = True
    ox, oy = (ux > g.ex) & ~exm[None], (uy > g.ey) & ~eym[None]
    return dict(cell=cell, calibrated=calib, edges_used=int((ux > 0).sum() + (uy > 0).sum()),
                overused_raw=int((ux > g.ex).sum() + (uy > g.ey).sum()),
                overused_after_pin_exempt=int(ox.sum() + oy.sum()),
                zero_cap_used=int(((ux > 0) & (g.ex == 0)).sum() + ((uy > 0) & (g.ey == 0)).sum()))


if __name__ == "__main__":
    for c in (2.5,):
        print(json.dumps(fit(c)), flush=True)


def arm_k(out):
    """Arm K: plan on the calibrated grid (negotiation), lay with guided.py."""
    orig = E.see_copper

    def sc(g, b, rules, keep):
        n = orig(g, b, rules, keep)
        calibrate(g)
        return n
    E.see_copper = sc
    sys.argv += ["--see-copper"]
    Path(out).mkdir(parents=True, exist_ok=True)
    return E.lay(Path(out))
