"""E385 step 1: section score. Each window of a routed board against the designer's same window.

uv run python scripts/section_score.py [--run fr-keepout@v63-e14-c1] [--suite dev-v2-rs2] [--only SUBSTR] [--sizes 5,10,20]
Output: runs/builder/e385/<board>.json, <board>.png, summary.json (Spearman, timing).
Reuses tools/autopsy.py (parse_board, ratsnest, find_bundles, _side_by_side, bundle_report) by import.
"""
import argparse, importlib.util, json, math, statistics, sys, time, zlib, struct
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools" / "autopsy.py")
A = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = A
spec.loader.exec_module(A)

WEIGHTS = {"vias": 0.30, "sbs": 0.30, "gap": 0.10, "wire": 0.10, "opens": 0.20}
FORMULA = ("score = 0.30*s_vias + 0.30*s_sbs + 0.10*s_gap + 0.10*s_wire + 0.20*s_opens; "
           "s_vias=min(1,(d_vias+1)/(o_vias+1)); s_sbs=1 if d_sbs<2 else min(1,o_sbs/d_sbs); "
           "s_gap=min(1,(1-o_crammed+.05)/(1-d_crammed+.05)) with crammed = share of parallel-neighbour samples whose edge gap < 1.5*clearance; "
           "s_wire=min(1,(d_wire+1)/(o_wire+1)); s_opens=1/(1+open ratsnest lines crossing the window). "
           "Window is active when max(o_wire,d_wire)>=3mm or any via; deficit = (1-score) on active windows, else 0.")


def clip(s, x0, y0, x1, y1):
    """Liang-Barsky: the part of segment s inside the window, or None."""
    dx, dy = s[2] - s[0], s[3] - s[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, s[0] - x0), (dx, x1 - s[0]), (-dy, s[1] - y0), (dy, y1 - s[1])):
        if abs(p) < 1e-12:
            if q < 0:
                return None
        else:
            r = q / p
            if p < 0:
                t0 = max(t0, r)
            else:
                t1 = min(t1, r)
            if t0 > t1:
                return None
    return (s[0] + t0 * dx, s[1] + t0 * dy, s[0] + t1 * dx, s[1] + t1 * dy, s[4], s[5])


def gap_samples(b, clearance, step=0.5, reach=1.5):
    """[(x, y, edge gap mm)] for samples of every wire that has a parallel other-net wire on its layer within reach."""
    segs = [(t[0], t[1], t[2], t[3], t[4], t[5], t[6]) for t in b["tracks"] if t[6] and math.hypot(t[2] - t[0], t[3] - t[1]) > 1e-6]
    cell = 2.0
    grid = {}
    for i, s in enumerate(segs):
        for gx in range(int(min(s[0], s[2]) // cell) - 1, int(max(s[0], s[2]) // cell) + 2):
            for gy in range(int(min(s[1], s[3]) // cell) - 1, int(max(s[1], s[3]) // cell) + 2):
                grid.setdefault((gx, gy, s[5]), []).append(i)
    out = []
    for i, s in enumerate(segs):
        L = math.hypot(s[2] - s[0], s[3] - s[1])
        ux, uy = (s[2] - s[0]) / L, (s[3] - s[1]) / L
        n = max(1, int(L / step))
        for k in range(n):
            px, py = s[0] + ux * (k + 0.5) * L / n, s[1] + uy * (k + 0.5) * L / n
            best = None
            for j in grid.get((int(px // cell), int(py // cell), s[5]), ()):
                o = segs[j]
                if o[6] == s[6]:
                    continue
                Lo = math.hypot(o[2] - o[0], o[3] - o[1])
                if abs(ux * (o[2] - o[0]) / Lo + uy * (o[3] - o[1]) / Lo) < 0.94:
                    continue
                d = A._pt_seg(px, py, o) - (s[4] + o[4]) / 2
                if d < reach and (best is None or d < best):
                    best = d
            if best is not None:
                out.append((px, py, max(best, 0.0)))
    return np.array(out) if out else np.zeros((0, 3))


class Side:
    """One board (ours or designer's) prepared for window queries."""

    def __init__(self, b, clearance):
        self.b = b
        self.segs = np.array([[t[0], t[1], t[2], t[3], t[4], t[5], t[6]] for t in b["tracks"]]) if b["tracks"] else np.zeros((0, 7))
        self.vias = np.array([[v[0], v[1]] for v in b["vias"]]) if b["vias"] else np.zeros((0, 2))
        self.gaps = gap_samples(b, clearance)
        self.clear = clearance
        self.names = b["nets"]
        self.pinends = []

    def window(self, w, bundles):
        x0, y0, x1, y1 = w
        S = self.segs
        if len(S):
            m = (np.maximum(S[:, 0], S[:, 2]) >= x0) & (np.minimum(S[:, 0], S[:, 2]) <= x1) & \
                (np.maximum(S[:, 1], S[:, 3]) >= y0) & (np.minimum(S[:, 1], S[:, 3]) <= y1)
            cl = [c for c in (clip(tuple(r), x0, y0, x1, y1) for r in S[m]) for c in [c] if c]
            nets = S[m][:, 6].astype(int)
            byn = {}
            for r, nn in zip(S[m], nets):
                c = clip(tuple(r), x0, y0, x1, y1)
                if c:
                    byn.setdefault(self.names[nn], []).append(c)
        else:
            cl, byn = [], {}
        wire = sum(math.hypot(c[2] - c[0], c[3] - c[1]) for c in cl)
        V = self.vias
        nv = int(((V[:, 0] >= x0) & (V[:, 0] <= x1) & (V[:, 1] >= y0) & (V[:, 1] <= y1)).sum()) if len(V) else 0
        sbs = 0.0
        for bd in bundles:
            bx0, by0, bx1, by1 = bd["bbox"]
            if bx1 < x0 or bx0 > x1 or by1 < y0 or by0 > y1:
                continue
            ns = bd["nets"]
            pp = bd["pp"]
            for i in range(len(ns) - 1):
                if ns[i] in byn and ns[i + 1] in byn:
                    sbs += A._side_by_side(byn[ns[i]], byn[ns[i + 1]], pitch=pp)
        G = self.gaps
        if len(G):
            gm = (G[:, 0] >= x0) & (G[:, 0] <= x1) & (G[:, 1] >= y0) & (G[:, 1] <= y1)
            g = G[gm][:, 2]
        else:
            g = np.zeros(0)
        r = {"vias": nv, "wire_mm": round(wire, 1), "sbs_mm": round(sbs, 1), "gap_n": int(len(g))}
        r["nets"] = len(byn)
        lw = {}
        for c in cl:
            lw[int(c[5])] = lw.get(int(c[5]), 0.0) + math.hypot(c[2] - c[0], c[3] - c[1])
        tot = sum(lw.values()) or 1.0
        r["lay_share"] = [round(lw.get(k, 0.0) / tot, 3) for k in (0, 1)]
        r["pads"] = sum(1 for q in self.b["pads"] if x0 <= q[0] <= x1 and y0 <= q[1] <= y1)
        r["pin_row"] = sum(1 for q in self.pinends if x0 <= q[0] <= x1 and y0 <= q[1] <= y1)
        if len(g):
            r["gap_median"] = round(float(np.median(g)), 3)
            r["gap_spread"] = round(float(np.percentile(g, 75) - np.percentile(g, 25)), 3)
            r["crammed"] = round(float((g < 1.5 * self.clear).mean()), 3)
        else:
            r["gap_median"] = r["gap_spread"] = None
            r["crammed"] = 0.0
        return r


def seg_hits_rect(a, b, w):
    x0, y0, x1, y1 = w
    return clip((a[0], a[1], b[0], b[1], 0, 0), x0, y0, x1, y1) is not None


def score_window(o, d, nopen):
    s_v = min(1.0, (d["vias"] + 1) / (o["vias"] + 1))
    s_s = 1.0 if d["sbs_mm"] < 2 else min(1.0, o["sbs_mm"] / d["sbs_mm"])
    s_g = min(1.0, (1 - o["crammed"] + .05) / (1 - d["crammed"] + .05))
    s_w = min(1.0, (d["wire_mm"] + 1) / (o["wire_mm"] + 1))
    s_o = 1.0 / (1 + nopen)
    rest = (WEIGHTS["vias"] * s_v + WEIGHTS["sbs"] * s_s + WEIGHTS["gap"] * s_g + WEIGHTS["wire"] * s_w) / max(1e-9, 1 - WEIGHTS["opens"])
    sc = s_o * rest   # E385 s3: opens first, an opened window always scores below the same window routed whole
    active = max(o["wire_mm"], d["wire_mm"]) >= 3 or o["vias"] or d["vias"]
    return {"score": round(sc, 3), "active": bool(active), "parts": [round(x, 3) for x in (s_v, s_s, s_g, s_w, s_o)]}


def png(path, w, h, rgb):
    raw = b"".join(b"\x00" + rgb[y].tobytes() for y in range(h))
    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) +
                           chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


LCOL = [(220, 50, 50), (50, 90, 220), (40, 170, 70), (200, 150, 30), (150, 60, 200), (30, 170, 170)]


def draw_panel(img, ox, oy, b, bbox, sc, heat=None, boxes=(), opens=()):
    def P(x, y):
        return int(ox + (x - bbox[0]) * sc), int(oy + (y - bbox[1]) * sc)
    H, Wd = img.shape[:2]
    if heat:
        for (x0, y0, x1, y1), v in heat:
            a, bq = P(x0, y0)
            c, dq = P(x1, y1)
            a, c, bq, dq = max(a, 0), min(c, Wd), max(bq, 0), min(dq, H)
            col = np.array([255, int(255 * v), int(255 * v)], dtype=np.float32) if v < 0.999 else None
            if col is not None and c > a and dq > bq:
                img[bq:dq, a:c] = (img[bq:dq, a:c] * 0.45 + col * 0.55).astype(np.uint8)

    def line(p, q, col):
        n = max(abs(q[0] - p[0]), abs(q[1] - p[1]), 1)
        xs = np.linspace(p[0], q[0], n + 1).astype(int)
        ys = np.linspace(p[1], q[1], n + 1).astype(int)
        k = (xs >= 0) & (xs < Wd) & (ys >= 0) & (ys < H)
        img[ys[k], xs[k]] = col
    for t in b["tracks"]:
        line(P(t[0], t[1]), P(t[2], t[3]), LCOL[t[5] % len(LCOL)])
    for v in b["vias"]:
        x, y = P(v[0], v[1])
        if 1 <= x < Wd - 1 and 1 <= y < H - 1:
            img[y - 1:y + 2, x - 1:x + 2] = (0, 0, 0)
    for a, c in opens:
        line(P(*a), P(*c), (255, 0, 255))
    for (x0, y0, x1, y1) in boxes:
        p, q = P(x0, y0), P(x1, y1)
        for pp, qq in ((p, (q[0], p[1])), ((q[0], p[1]), q), (q, (p[0], q[1])), ((p[0], q[1]), p)):
            line(pp, qq, (0, 0, 0))


def tile(bbox, size, stride):
    xs = np.arange(bbox[0], bbox[2] - 0.01, stride)
    ys = np.arange(bbox[1], bbox[3] - 0.01, stride)
    return [(float(x), float(y), float(x + size), float(y + size)) for y in ys for x in xs]


def run_board(name, rd, suite_dir, outdir, sizes, main_size=10):
    t0 = time.time()
    short = name[len("pcbench__"):]
    routed = suite_dir / name / "s0" / "routed.kicad_pcb"
    inp = suite_dir / name / "s0" / "input.kicad_pcb"
    des = ROOT / "runs" / "fixtures" / short / "raw.kicad_pcb"
    b, d, bi = A.parse_board(routed), A.parse_board(des), A.parse_board(inp)
    seg_in = A.ratsnest(bi, max_pads=5000)
    clear = 0.15
    aj = ROOT / "runs" / "autopsy" / rd / suite_dir.name / (name + ".json")
    opens = []
    if aj.exists():
        j = json.load(open(aj))
        clear = j.get("rules", {}).get("clearance", clear)
        opens = [(tuple(o["a"]), tuple(o["b"])) for o in j.get("list", [])]
    rep = A.bundle_report(b, d, bi, str(inp), seg_in, limit=500)
    found = A.find_bundles(bi, str(inp), seg_in)
    bundles = []
    for bd in found:
        pts = bd["ends_a"] + bd["ends_b"]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        bundles.append({"nets": bd["nets"], "pp": min(bd["pitch_a"], bd["pitch_b"]), "a": bd["a"], "b": bd["b"],
                        "bbox": [min(xs) - 1, min(ys) - 1, max(xs) + 1, max(ys) + 1]})
    so, sd = Side(b, clear), Side(d, clear)
    so.pinends = [p for bd in found for p in bd["ends_a"] + bd["ends_b"]]
    bb = list(b["bbox"])
    res = {"board": name, "clearance": clear, "formula": FORMULA, "weights": WEIGHTS, "bundle_score": rep.get("score"),
           "opens": len(opens), "sizes": {}}
    for size in sizes:
        wins = [("tile", w) for w in tile(bb, size, size / 2)] + [("bundle", tuple(bd["bbox"])) for bd in bundles]
        rows = []
        for kind, w in wins:
            o, dd = so.window(w, bundles), sd.window(w, bundles)
            nop = sum(1 for a, c in opens if seg_hits_rect(a, c, w))
            sc = score_window(o, dd, nop)
            rows.append({"kind": kind, "win": [round(v, 1) for v in w], "ours": o, "designer": dd, "opens": nop, **sc})
        act = [r for r in rows if r["active"]]
        defs = [1 - r["score"] for r in act]
        tiles = [r for r in act if r["kind"] == "tile"]
        tdef = [1 - r["score"] for r in tiles]
        worst = sorted(act, key=lambda r: r["score"])[:5]
        # worst tiles that do not overlap an already listed one (for a readable table)
        pick = []
        for r in sorted(tiles, key=lambda r: r["score"]):
            w = r["win"]
            if all(w[2] <= p["win"][0] or w[0] >= p["win"][2] or w[3] <= p["win"][1] or w[1] >= p["win"][3] for p in pick):
                pick.append(r)
            if len(pick) == 5:
                break
        res["sizes"][str(size)] = {"windows": len(rows), "active": len(act), "deficit_sum": round(sum(defs), 2),
                                   "deficit_mean": round(sum(defs) / len(defs), 4) if defs else 0.0,
                                   "tile_deficit_mean": round(sum(tdef) / len(tdef), 4) if tdef else 0.0,
                                   "worst5": worst, "worst5_tiles_disjoint": pick,
                                   "all": rows if size == main_size else None}
        if size == main_size:
            heat = [(tuple(r["win"]), r["score"]) for r in sorted(tiles, key=lambda r: -r["score"])]
            sc = min(560 / (bb[2] - bb[0]), 560 / (bb[3] - bb[1]))
            wpx, hpx = int((bb[2] - bb[0]) * sc) + 20, int((bb[3] - bb[1]) * sc) + 20
            img = np.full((hpx, wpx * 2 + 10, 3), 255, dtype=np.uint8)
            boxes = [tuple(r["win"]) for r in pick[:5]]
            draw_panel(img, 10, 10, b, bb, sc, heat=heat, boxes=boxes, opens=opens)
            draw_panel(img, wpx + 10, 10, d, bb, sc, heat=None, boxes=boxes)
            png(outdir / (name + ".png"), img.shape[1], img.shape[0], img)
    res["seconds"] = round(time.time() - t0, 1)
    (outdir / (name + ".json")).write_text(json.dumps(res))
    return res


def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = ranks(x), ranks(y)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return round(num / den, 3) if den else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="fr-keepout@v63-e14-c1")
    ap.add_argument("--suite", default="dev-v2-rs2")
    ap.add_argument("--only", default="")
    ap.add_argument("--sizes", default="5,10,20")
    ap.add_argument("--dump-all", default="", help="write one row per active 10 mm window of every board to this jsonl")
    ap.add_argument("--out", default=str(ROOT / "runs" / "builder" / "e385"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sd = ROOT / "runs" / "eval" / a.run / a.suite
    sizes = [float(s) for s in a.sizes.split(",")]
    sizes = [int(s) if s == int(s) else s for s in sizes]
    boards = sorted(p.name for p in sd.iterdir() if p.name.startswith("pcbench__") and a.only in p.name)
    allr = []
    for n in boards:
        try:
            r = run_board(n, a.run, sd, out, sizes)
        except Exception as e:  # keep going; report
            print("FAIL", n, repr(e)[:100])
            continue
        allr.append(r)
        if a.dump_all:
            with open(a.dump_all, "a") as fh:
                for w in r["sizes"]["10"]["all"]:
                    if w["active"]:
                        fh.write(json.dumps({"board": n, **w}) + "\n")
        print(n[9:40], r["seconds"], "s", "bundle", r["bundle_score"], "def10", r["sizes"]["10"]["deficit_mean"] if "10" in r["sizes"] else "")
    summ = {"boards": len(allr), "max_seconds": max((r["seconds"] for r in allr), default=0), "spearman": {}}
    for s in sizes:
        k = str(s)
        pts = [(r["sizes"][k]["deficit_sum"], r["sizes"][k]["deficit_mean"], r["bundle_score"]) for r in allr if r["bundle_score"] is not None]
        if len(pts) > 3:
            summ["spearman"][k] = {"n": len(pts), "sum_vs_bundle": spearman([p[0] for p in pts], [p[2] for p in pts]),
                                   "mean_vs_bundle": spearman([p[1] for p in pts], [p[2] for p in pts])}
    (out / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
