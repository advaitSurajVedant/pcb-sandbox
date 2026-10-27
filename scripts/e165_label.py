"""E165 step 1: dense harm label per laid net on the E164 boards (plans in runs/builder/e164/<board>/plan.kicad_pcb).
label(n) = sum over other connections c whose straight line meets the bbox of n's copper on layer L, of
(d_with - d_without)/d_without, shortest 4-connected grid path on layer L around pads/edge only (+ n's copper);
blocked with n counts 3. usage: e165_label.py <board> [budget_s]  -> runs/builder/e165/<board>.json"""
import json, sys, time
from pathlib import Path
import numpy as np
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "tools"))
import autopsy as A

PITCH = 0.15
MARGIN = 3.0


def bfs(free, s, t, cap):
    """steps of the shortest 4-connected path in a boolean window, or None."""
    if s == t:
        return 0
    seen = np.zeros_like(free)
    seen[s] = True
    front = seen.copy()
    for step in range(1, cap):
        n = np.zeros_like(front)
        n[1:] |= front[:-1]
        n[:-1] |= front[1:]
        n[:, 1:] |= front[:, :-1]
        n[:, :-1] |= front[:, 1:]
        n &= free & ~seen
        if not n.any():
            return None
        if n[t]:
            return step
        seen |= n
        front = n
    return None


def seg_meets_box(x0, y0, x1, y1, bx0, by0, bx1, by1):
    t0, t1 = 0.0, 1.0
    for p, q, lo, hi in ((x0, x1 - x0, bx0, bx1), (y0, y1 - y0, by0, by1)):
        if abs(q) < 1e-12:
            if p < lo or p > hi:
                return False
        else:
            a, b = (lo - p) / q, (hi - p) / q
            if a > b:
                a, b = b, a
            t0, t1 = max(t0, a), min(t1, b)
            if t0 > t1:
                return False
    return True


def main(name, budget):
    t0 = time.monotonic()
    w = root / "runs/builder/e164" / name
    bi = A.parse_board(w / "input.kicad_pcb")
    bp = A.parse_board(w / "plan.kicad_pcb")
    rules = A.board_rules(w / "input.kicad_pcb")
    widths = rules.get("widths") or {}
    wd = rules["default_width"]
    gr = A.Grid(bi, rules["clearance"], wd, rules["via"], rules["edge_clearance"], pitch=PITCH, zones=False)
    g = gr.g
    segs = A.ratsnest(bi, max_pads=5000)
    names_i = bi["nets"]
    pad_masks = {}
    for p in bi["pads"]:
        pad_masks[(round(p[0], 3), round(p[1], 3))] = p[6]
    # copper of each net in the plan: tracks per layer, vias
    cop = {}
    for t in bp["tracks"]:
        if t[6]:
            cop.setdefault(bp["nets"][t[6]], []).append(t)
    vias = {}
    for v in bp["vias"]:
        if v[4]:
            vias.setdefault(bp["nets"][v[4]], []).append(v)
    laid = [n for n in cop if n in {names_i[s[4]] for s in segs}]
    rt = rules["clearance"] + wd / 2
    base = {}   # (conn idx, layer) -> d0

    def cell(x, y):
        return int(round((y - gr.y0) / g)), int(round((x - gr.x0) / g))

    def free_for(L, m):
        o = gr.pads[L]
        return (o == 0) | (o == m)

    out = {}
    nconn = len(segs)
    for n in laid:
        if time.monotonic() - t0 > budget:
            break
        lab = 0.0
        cross = 0
        for s in segs:
            if names_i[s[4]] == n:
                continue
            for t in cop[n]:
                if A._seg_cross(s, (t[0], t[1], t[2], t[3], 0)):
                    cross += 1
                    break
        for L in sorted({t[5] for t in cop[n]}):
            obs = np.zeros((gr.H, gr.W), np.int32)
            ts = [t for t in cop[n] if t[5] == L]
            for t in ts:
                gr._capsule([obs], 1, t[0], t[1], t[2], t[3], t[4] / 2 + rt)
            for v in vias.get(n, []):
                if v[5] & (1 << L):
                    gr._disk([obs], 1, v[0], v[1], v[2] / 2 + rt)
            xs = [t[0] for t in ts] + [t[2] for t in ts]
            ys = [t[1] for t in ts] + [t[3] for t in ts]
            bx0, bx1, by0, by1 = min(xs) - 0.2, max(xs) + 0.2, min(ys) - 0.2, max(ys) + 0.2
            for ci, s in enumerate(segs):
                m = s[4]
                if names_i[m] == n:
                    continue
                if not seg_meets_box(s[0], s[1], s[2], s[3], bx0, by0, bx1, by1):
                    continue
                ma = pad_masks.get((round(s[0], 3), round(s[1], 3)), 0)
                mb = pad_masks.get((round(s[2], 3), round(s[3], 3)), 0)
                if not (ma >> L) & 1 or not (mb >> L) & 1:
                    continue
                ya, xa = cell(s[0], s[1])
                yb, xb = cell(s[2], s[3])
                r0 = max(0, min(ya, yb) - int(MARGIN / g))
                r1 = min(gr.H, max(ya, yb) + int(MARGIN / g) + 1)
                c0 = max(0, min(xa, xb) - int(MARGIN / g))
                c1 = min(gr.W, max(xa, xb) + int(MARGIN / g) + 1)
                fr = free_for(L, m)[r0:r1, c0:c1].copy()
                sa, sb = (ya - r0, xa - c0), (yb - r0, xb - c0)
                fr[sa] = True
                fr[sb] = True
                cap = 4 * (r1 - r0 + c1 - c0)
                key = (ci, L)
                if key not in base:
                    base[key] = bfs(fr, sa, sb, cap)
                d0 = base[key]
                if not d0:
                    continue
                fr2 = fr & (obs[r0:r1, c0:c1] == 0)
                fr2[sa] = True
                fr2[sb] = True
                d1 = bfs(fr2, sa, sb, cap)
                lab += 3.0 if d1 is None else max(0.0, (d1 - d0) / d0)
        out[n] = {"label": round(lab, 3), "cross": cross}
    json.dump({"board": name, "conns": nconn, "laid": len(laid), "done": len(out), "pitch": g,
               "wall_s": round(time.monotonic() - t0, 1), "nets": out},
              open(root / "runs/builder/e165" / (name + ".json"), "w"))
    print(name, len(laid), len(out), round(time.monotonic() - t0, 1), flush=True)


if __name__ == "__main__":
    (root / "runs/builder/e165").mkdir(parents=True, exist_ok=True)
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 420)
