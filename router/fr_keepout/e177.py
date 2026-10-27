"""E177 (default off, PCB_E177 = "model" | "plain"): an early layer change for the 30 connections most likely to end open for want of a
layer change. Each pick gets one through via laid in the DSN wiring section, beside one of its two pad ends, on its own net, so
Freerouting can leave that end on either layer. "model" ranks by the E167 via-open MLP (runs/builder/e177/model.npz, trained by
scripts/e177_train_model.py); "plain" by ratsnest crossing count, ties by length (arm c: same number of changes).
Via spot: ring around the pad end, first candidate that clears every other net's pad, via and track by max(board clearance, solder
mask margin 0.254 mm) and the board edge; picks with no legal spot are skipped and counted."""
from __future__ import annotations

import importlib.util
import math
import os
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
MODEL = ROOT / "runs/builder/e177/model.npz"
TOP_N = 30
MASK_MARGIN = 0.254
FEATS = ["len", "cross", "dens0", "pitch0", "edge0", "mask0", "tht0",
         "dens1", "pitch1", "edge1", "mask1", "tht1", "layers", "board_conns"]
LOG = {"len", "dens0", "dens1", "board_conns", "cross"}
_A = None


def autopsy():
    global _A
    if _A is None:
        spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
        _A = importlib.util.module_from_spec(spec)
        sys.modules.setdefault("autopsy", _A)
        spec.loader.exec_module(_A)
    return _A


def mode() -> str:
    m = os.environ.get("PCB_E177", "")
    return m if m in ("model", "plain") else ""


def feats(bi, segs):
    """Per connection features from the bare board (same as scripts/e167_data.feats)."""
    pads = bi["pads"]
    box = bi["bbox"]
    P = np.array([[p[0], p[1]] for p in pads]) if pads else np.zeros((0, 2))
    nl = len(bi["layers"])
    arr = np.array([s[:4] for s in segs]) if segs else np.zeros((0, 4))
    g = np.array([s[4] for s in segs])
    res = []
    for s in segs:
        x1, y1, x2, y2 = s[:4]
        d1 = (x2 - x1) * (arr[:, 1] - y1) - (y2 - y1) * (arr[:, 0] - x1)
        d2 = (x2 - x1) * (arr[:, 3] - y1) - (y2 - y1) * (arr[:, 2] - x1)
        e1 = (arr[:, 2] - arr[:, 0]) * (y1 - arr[:, 1]) - (arr[:, 3] - arr[:, 1]) * (x1 - arr[:, 0])
        e2 = (arr[:, 2] - arr[:, 0]) * (y2 - arr[:, 1]) - (arr[:, 3] - arr[:, 1]) * (x2 - arr[:, 0])
        f = {"len": math.hypot(x2 - x1, y2 - y1), "cross": int(((d1 * d2 < 0) & (e1 * e2 < 0) & (g != s[4])).sum()),
             "layers": nl, "board_conns": len(segs)}
        for k, (x, y) in enumerate(((x1, y1), (x2, y2))):
            d = np.hypot(P[:, 0] - x, P[:, 1] - y)
            near = np.sort(d)
            f[f"dens{k}"] = int((d <= 2.0).sum()) - 1
            f[f"pitch{k}"] = float(near[1]) if len(near) > 1 else 0.0
            f[f"edge{k}"] = float(min(x - box[0], box[2] - x, y - box[1], box[3] - y))
            j = int(np.argmin(d))
            f[f"mask{k}"] = int(pads[j][6])
            f[f"tht{k}"] = int(bin(pads[j][6]).count("1") >= nl and nl > 1)
        res.append(f)
    return res


def matrix(rows):
    X = np.array([[float(r.get(k, 0) or 0) for k in FEATS] for r in rows], dtype=np.float64)
    for i, k in enumerate(FEATS):
        if k in LOG:
            X[:, i] = np.log1p(np.maximum(X[:, i], 0))
    return X


def mlp_score(X, path=MODEL):
    z = np.load(path)
    out = []
    for s in range(int(z["seeds"])):
        h = np.maximum(0, (X - z[f"mu{s}"]) / z[f"sd{s}"] @ z[f"w0_{s}"].T + z[f"b0_{s}"])
        out.append((h @ z[f"w1_{s}"].T + z[f"b1_{s}"])[:, 0])
    return np.mean(out, axis=0)


def picks(inp, which: str, n: int = TOP_N):
    """(board dict, [{"net", "a", "b", "score"}...]) the top n connections by `which` ("model" | "plain")."""
    A = autopsy()
    bi = A.parse_board(str(inp))
    segs = A.ratsnest(bi, max_pads=5000)
    if not segs:
        return bi, []
    fe = feats(bi, segs)
    if which == "model":
        sc = mlp_score(matrix(fe))
        order = np.argsort(-sc, kind="mergesort")
    else:
        sc = np.array([r["cross"] for r in fe], dtype=float)
        order = np.lexsort((-np.array([r["len"] for r in fe]), -sc))   # crossings first, then longer first
    out = []
    for i in order[:n]:
        s = segs[int(i)]
        out.append({"net": bi["nets"][s[4]], "a": tuple(s[:2]), "b": tuple(s[2:4]), "score": float(sc[i]), "netid": s[4]})
    return bi, out


def _seg_dist(px, py, t):
    x1, y1, x2, y2 = t[:4]
    dx, dy = x2 - x1, y2 - y1
    L = dx * dx + dy * dy
    u = 0.0 if L == 0 else max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / L))
    return math.hypot(px - (x1 + u * dx), py - (y1 + u * dy))


def spot_ok(bi, x, y, r, netid, clr, placed):
    """May a via of radius r (mm) sit at (x, y) on net netid: clear of other nets' pads/vias/tracks and the board edge."""
    need = max(clr, MASK_MARGIN)
    for p in bi["pads"]:
        if p[7] == netid:
            continue
        hw = max(p[2], p[3]) / 2          # circumscribed square: safe for rotated pads
        dx, dy = max(abs(x - p[0]) - hw, 0), max(abs(y - p[1]) - hw, 0)
        if math.hypot(dx, dy) < r + need:
            return False
    for v in list(bi["vias"]) + placed:
        if v[4] != netid and math.hypot(x - v[0], y - v[1]) < r + v[2] / 2 + need:
            return False
    for t in bi["tracks"]:
        if t[6] != netid and _seg_dist(x, y, t) < r + t[4] / 2 + need:
            return False
    box = bi["bbox"]
    return min(x - box[0], box[2] - x, y - box[1], box[3] - y) >= r + clr


def lay(text: str, bi, chosen, clr_mm: float):
    """Add one via per pick to the DSN wiring section. Returns (text, stats)."""
    m = re.search(r'\(via\s+"(Via\[[^"]*)"\)', text)
    st = {"picked": len(chosen), "placed": 0, "no_spot": 0, "no_net": 0, "no_via": 0, "vias": []}
    if not m:
        st["no_via"] = len(chosen)
        return text, st
    vname = m.group(1)
    dm = re.search(r"_([\d.]+):([\d.]+)_um", vname)
    dia = float(dm.group(1)) / 1000 if dm else 0.6
    r = dia / 2
    placed, lines = [], []
    pad_of = {}
    for p in bi["pads"]:
        pad_of.setdefault((round(p[0], 1), round(p[1], 1), p[7]), p)
    for c in chosen:
        nm = c["net"]
        dsn = nm
        if nm.startswith("~") and "{" not in nm and ("~{%s}" % nm[1:]) in text:   # DSN keeps KiCad's ~{NAME}
            dsn = "~{%s}" % nm[1:]
        spot = None
        ends = sorted((c["a"], c["b"]), key=lambda e: sum(1 for p in bi["pads"] if math.hypot(p[0] - e[0], p[1] - e[1]) < 2.0))
        for e in ends:                                   # the end with fewer neighbours first
            p = pad_of.get((round(e[0], 1), round(e[1], 1), c["netid"]))
            hw = max(p[2], p[3]) / 2 if p else 0.3
            for gap in (0.15, 0.3, 0.5, 0.8):
                rad = hw + r + gap
                for k in range(16):
                    a = 2 * math.pi * k / 16
                    x, y = e[0] + rad * math.cos(a), e[1] + rad * math.sin(a)
                    if spot_ok(bi, x, y, r, c["netid"], clr_mm, placed):
                        spot = (x, y)
                        break
                if spot:
                    break
            if spot:
                break
        if not spot:
            st["no_spot"] += 1
            continue
        placed.append([spot[0], spot[1], dia, 0.3, c["netid"], 3])
        q = '"%s"' % dsn if re.search(r'[\s()~{}]', dsn) else dsn
        lines.append("    (via %s %.0f %.0f (net %s) (type protect))" % (vname if " " not in vname else '"%s"' % vname,
                                                                        spot[0] * 1000, -spot[1] * 1000, q))
        st["placed"] += 1
        st["vias"].append({"net": nm, "at": [round(spot[0], 3), round(spot[1], 3)]})
    if not lines:
        return text, st
    i = text.find("(wiring")
    if i < 0:
        st["no_via"] = len(chosen)
        return text, st
    j = i + len("(wiring")
    return text[:j] + "\n" + "\n".join(lines) + text[j:], st


def apply(text: str, inp, clr_mm: float):
    """PCB_E177 hook: returns (text, info). Never raises: on any failure the DSN is left as it was."""
    w = mode()
    if not w:
        return text, {}
    try:
        bi, ch = picks(inp, w, int(os.environ.get("PCB_E177_K", TOP_N)))  # E180: K setting, default 30
        text, st = lay(text, bi, ch, clr_mm)
        st["mode"] = w
        return text, st
    except Exception as e:  # noqa: BLE001
        return text, {"mode": w, "error": str(e)[:200]}
