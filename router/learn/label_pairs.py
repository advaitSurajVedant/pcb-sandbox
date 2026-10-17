"""pcb-ytr6 part 1: connection-pair examples from designers' routed boards (non-suite fixtures).

usage: python3 -m router.learn.label_pairs [out_dir] [--limit N] [--only ID] [--jobs 8] [--suite]
  default: every runs/fixtures/<id> NOT among the 91 suite boards; --suite labels the 91 suite boards instead
  (used as the evaluation set; never trained on). Writes <out>/labels/<id>.json (small summary) and
  <out>/pairs/<id>.npz (X, y, conn_a, conn_b, conn_order) ; then python3 -m router.learn.label_pairs --merge.
Definitions (mm):
 connection = edge of the minimum spanning tree over the pads of one net (nets with 2..80 pads).
 candidate pair (different nets): endpoint distances d_ss+d_ee (best of the two orientations) both <= 5,
   or lines within 10 deg and perpendicular offset <= 3 with projected overlap >= 3.
 positive: the two nets run side by side (same rule as label_boards.py: parallel <= 3 deg, same layer, edge gap
   <= 1.25 c, summed overlap >= 3 mm) AND one such overlap's midpoint lies within 2 mm of both straight lines.
 order label per connection: its net's rank (0 inner .. 1 outer, by distance to board centre) inside its
   side-by-side group, else -1 (proxy, as in LABELS.md).
 symmetry flag: another connection exists with the same footprint-pair signature and same relative offset
   (rounded 0.1 mm, direction-normalised), i.e. a repeated channel.
"""
import json
import math
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
NM = 1e6
MIN_LEN, ANG, GAP_X = 3.0, 3.0, 1.25
CAND_D, CAND_ANG, CAND_OFF, TOL = 5.0, 10.0, 3.0, 2.0
FEATURES = ["d_ss", "d_ee", "d_min_sum", "cos_angle", "len_ratio", "len_a", "len_b", "same_src_part",
            "same_dst_part", "pitch_a", "pitch_b", "both_smd", "layer_same", "symmetry_a", "symmetry_b",
            "perp_off", "proj_overlap"]


def seg_pt(px, py, a):
    dx, dy = a[2] - a[0], a[3] - a[1]
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / L2))
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy)


def mst(pts):
    n = len(pts)
    inT = [False] * n
    d = [1e18] * n
    par = [-1] * n
    d[0] = 0
    out = []
    for _ in range(n):
        u = min((i for i in range(n) if not inT[i]), key=lambda i: d[i])
        inT[u] = True
        if par[u] >= 0:
            out.append((par[u], u))
        for v in range(n):
            if not inT[v]:
                w = math.hypot(pts[u][0] - pts[v][0], pts[u][1] - pts[v][1])
                if w < d[v]:
                    d[v], par[v] = w, u
    return out


def overlaps(segs, c):
    """side-by-side events: dict (n1,n2,layer) -> [total_len, [(mx,my,len)]]"""
    cell = 2.0
    grid = defaultdict(list)
    for i, s in enumerate(segs):
        x0, x1 = sorted((s[0], s[2]))
        y0, y1 = sorted((s[1], s[3]))
        r = 1.25 * c + s[4]
        for gx in range(int((x0 - r) // cell), int((x1 + r) // cell) + 1):
            for gy in range(int((y0 - r) // cell), int((y1 + r) // cell) + 1):
                grid[(gx, gy)].append(i)
    seen = set()
    acc = defaultdict(lambda: [0.0, []])
    ca = math.cos(math.radians(ANG))
    for lst in grid.values():
        for ii, i in enumerate(lst):
            a = segs[i]
            la = math.hypot(a[2] - a[0], a[3] - a[1])
            if la < 1e-6:
                continue
            ux, uy = (a[2] - a[0]) / la, (a[3] - a[1]) / la
            for j in lst[ii + 1:]:
                if (i, j) in seen:
                    continue
                seen.add((i, j))
                s = segs[j]
                if s[6] == a[6] or s[5] != a[5] or not a[6] or not s[6]:
                    continue
                lb = math.hypot(s[2] - s[0], s[3] - s[1])
                if lb < 1e-6:
                    continue
                if abs(ux * (s[2] - s[0]) / lb + uy * (s[3] - s[1]) / lb) < ca:
                    continue
                nx, ny = -uy, ux
                d0 = (s[0] - a[0]) * nx + (s[1] - a[1]) * ny
                d1 = (s[2] - a[0]) * nx + (s[3] - a[1]) * ny
                if d0 * d1 < 0:
                    continue
                if abs((d0 + d1) / 2) - (a[4] + s[4]) / 2 > GAP_X * c:
                    continue
                t0 = (s[0] - a[0]) * ux + (s[1] - a[1]) * uy
                t1 = (s[2] - a[0]) * ux + (s[3] - a[1]) * uy
                lo, hi = max(0.0, min(t0, t1)), min(la, max(t0, t1))
                if hi - lo <= 0:
                    continue
                key = (a[6], s[6], a[5]) if a[6] < s[6] else (s[6], a[6], a[5])
                r = acc[key]
                r[0] += hi - lo
                tm = (lo + hi) / 2
                r[1].append((a[0] + ux * tm, a[1] + uy * tm, hi - lo))
    return {k: v for k, v in acc.items() if v[0] >= MIN_LEN}


def label(path, bid, outdir):
    import pcbnew
    b = pcbnew.LoadBoard(str(path))
    try:
        c = b.GetDesignSettings().m_NetSettings.GetDefaultNetclass().GetClearance() / NM or 0.2
    except Exception:
        c = 0.2
    segs = []
    for t in b.GetTracks():
        if t.GetClass() == "PCB_TRACK":
            s, e = t.GetStart(), t.GetEnd()
            segs.append((s.x / NM, s.y / NM, e.x / NM, e.y / NM, t.GetWidth() / NM, t.GetLayer(), t.GetNetname()))
    if len(segs) < 5:
        return {"board": bid, "skipped": "no copper", "segments": len(segs)}
    nets = defaultdict(list)  # net -> [(x,y,fp_idx,smd,layer,pitch)]
    fps = []
    for fi, fp in enumerate(b.GetFootprints()):
        fps.append((str(fp.GetFPID().GetUniStringLibId()), fp.GetPosition().x / NM, fp.GetPosition().y / NM))
        pl = [(p.GetPosition().x / NM, p.GetPosition().y / NM) for p in fp.Pads()]
        for p in fp.Pads():
            n = p.GetNetname()
            if not n:
                continue
            x, y = p.GetPosition().x / NM, p.GetPosition().y / NM
            dm = [math.hypot(x - qx, y - qy) for qx, qy in pl if (qx, qy) != (x, y)]
            pitch = min([d for d in dm if d > 0.05] or [0.0])
            nets[n].append((x, y, fi, 1 if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD else 0,
                            0 if p.IsOnLayer(pcbnew.F_Cu) else 1, pitch))
    bb = b.GetBoardEdgesBoundingBox()
    cx, cy = (bb.GetCenter().x / NM, bb.GetCenter().y / NM) if bb.GetWidth() else (0.0, 0.0)
    # connections
    conns = []  # (net, p0, p1)
    for n, pl in nets.items():
        if 2 <= len(pl) <= 80:
            for u, v in mst([(p[0], p[1]) for p in pl]):
                conns.append((n, pl[u], pl[v]))
    if len(conns) < 2:
        return {"board": bid, "skipped": "few connections"}
    # symmetry signature
    sig = defaultdict(int)
    csig = []
    for n, p, q in conns:
        a, bq = (p, q) if (fps[p[2]][0], p[0], p[1]) <= (fps[q[2]][0], q[0], q[1]) else (q, p)
        dx, dy = round(bq[0] - a[0], 1), round(bq[1] - a[1], 1)
        s = (fps[a[2]][0], fps[bq[2]][0], dx, dy)
        csig.append(s)
        sig[s] += 1
    sym = [1 if sig[s] > 1 else 0 for s in csig]
    ov = overlaps(segs, c)
    byp = defaultdict(list)
    for (n1, n2, ly), v in ov.items():
        byp[(n1, n2)].append(v[1])
    # groups for order label
    parent = {}

    def f(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for (n1, n2, ly) in ov:
        parent[f((n1, ly))] = f((n2, ly))
    ctr = defaultdict(lambda: [0.0, 0.0, 0.0])
    for s in segs:
        L = math.hypot(s[2] - s[0], s[3] - s[1])
        m = ctr[s[6]]
        m[0] += L * (s[0] + s[2]) / 2
        m[1] += L * (s[1] + s[3]) / 2
        m[2] += L
    members = defaultdict(set)
    for (n1, n2, ly) in ov:
        members[f((n1, ly))].update([n1, n2])
    order = {}
    for ms in members.values():
        ms = [m for m in ms if ctr[m][2] > 0]
        ms.sort(key=lambda m: math.hypot(ctr[m][0] / ctr[m][2] - cx, ctr[m][1] / ctr[m][2] - cy))
        for r, m in enumerate(ms):
            order[m] = r / max(1, len(ms) - 1)
    # candidates via grid on connection midpoints
    lines = [(p[0], p[1], q[0], q[1]) for _, p, q in conns]
    cell = 8.0
    grid = defaultdict(list)
    for i, l in enumerate(lines):
        for gx in range(int((min(l[0], l[2]) - 5) // cell), int((max(l[0], l[2]) + 5) // cell) + 1):
            for gy in range(int((min(l[1], l[3]) - 5) // cell), int((max(l[1], l[3]) + 5) // cell) + 1):
                if (gx, gy) in grid or True:
                    grid[(gx, gy)].append(i)
    cands = set()
    for lst in grid.values():
        if len(lst) > 400:
            lst = lst[:400]
        for ii, i in enumerate(lst):
            for j in lst[ii + 1:]:
                if conns[i][0] != conns[j][0]:
                    cands.add((min(i, j), max(i, j)))
    X, Y, A, B = [], [], [], []
    ca = math.cos(math.radians(CAND_ANG))
    for i, j in cands:
        li, lj = lines[i], lines[j]
        d_ss = math.hypot(li[0] - lj[0], li[1] - lj[1]) + math.hypot(li[2] - lj[2], li[3] - lj[3])
        d_cr = math.hypot(li[0] - lj[2], li[1] - lj[3]) + math.hypot(li[2] - lj[0], li[3] - lj[1])
        if d_cr < d_ss:
            lj = (lj[2], lj[3], lj[0], lj[1])
            d_ss = d_cr
            qi = (conns[j][2], conns[j][1])
        else:
            qi = (conns[j][1], conns[j][2])
        d1 = math.hypot(li[0] - lj[0], li[1] - lj[1])
        d2 = math.hypot(li[2] - lj[2], li[3] - lj[3])
        La = math.hypot(li[2] - li[0], li[3] - li[1])
        Lb = math.hypot(lj[2] - lj[0], lj[3] - lj[1])
        if La < 1e-6 or Lb < 1e-6:
            continue
        ux, uy = (li[2] - li[0]) / La, (li[3] - li[1]) / La
        cosang = (ux * (lj[2] - lj[0]) + uy * (lj[3] - lj[1])) / Lb
        mx, my = (lj[0] + lj[2]) / 2 - li[0], (lj[1] + lj[3]) / 2 - li[1]
        perp = abs(-uy * mx + ux * my)
        t0 = (lj[0] - li[0]) * ux + (lj[1] - li[1]) * uy
        t1 = (lj[2] - li[0]) * ux + (lj[3] - li[1]) * uy
        pov = min(La, max(t0, t1)) - max(0.0, min(t0, t1))
        end_ok = d1 <= CAND_D and d2 <= CAND_D
        par_ok = abs(cosang) >= ca and perp <= CAND_OFF and pov >= 3.0
        if not (end_ok or par_ok):
            continue
        pi0, pi1 = conns[i][1], conns[i][2]
        pj0, pj1 = qi
        n1, n2 = conns[i][0], conns[j][0]
        pos = 0
        for ev in byp.get((n1, n2) if n1 < n2 else (n2, n1), []):
            if any(seg_pt(e[0], e[1], li) <= TOL and seg_pt(e[0], e[1], lines[j]) <= TOL for e in ev):
                pos = 1
                break
        X.append([d1, d2, d1 + d2, cosang, min(La, Lb) / max(La, Lb), La, Lb,
                  1.0 if pi0[2] == pj0[2] else 0.0, 1.0 if pi1[2] == pj1[2] else 0.0,
                  pi0[5] + pj0[5], pi1[5] + pj1[5],
                  1.0 if (pi0[3] and pj0[3] and pi1[3] and pj1[3]) else 0.0,
                  1.0 if pi0[4] == pj0[4] else 0.0, sym[i], sym[j], perp, pov])
        Y.append(pos)
        A.append(i)
        B.append(j)
    co = np.array([order.get(n, -1.0) for n, _, _ in conns], dtype=np.float32)
    np.savez_compressed(outdir / "pairs" / f"{bid}.npz", X=np.array(X, dtype=np.float32).reshape(-1, len(FEATURES)),
                        y=np.array(Y, dtype=np.int8), a=np.array(A, dtype=np.int32), b=np.array(B, dtype=np.int32),
                        conn_order=co, conn_net=np.array([n for n, _, _ in conns]))
    return {"board": bid, "connections": len(conns), "pairs": len(Y), "positives": int(sum(Y)),
            "nets": len(nets), "segments": len(segs), "side_by_side_nets": len(ov), "clearance_mm": c}


def job(a):
    path, bid, outdir = a
    try:
        r = label(path, bid, outdir)
    except Exception as e:
        r = {"board": bid, "error": f"{type(e).__name__} {str(e)[:120]}"}
    (outdir / "labels" / f"{bid}.json").write_text(json.dumps(r))
    return r


def suite_ids():
    ids = set()
    for s in ("dev-v2", "place-v2"):
        for bd in json.load(open(ROOT / f"eval/suites/{s}.json"))["boards"]:
            ids.add(bd["id"])
            ids.add(bd["id"].removeprefix("pcbench__"))
    return ids


def merge(out):
    tot = defaultdict(int)
    Xs, Ys, G = [], [], []
    for f in sorted((out / "pairs").glob("*.npz")):
        z = np.load(f)
        if len(z["y"]) == 0:
            continue
        Xs.append(z["X"])
        Ys.append(z["y"])
        G.append(np.full(len(z["y"]), len(G), dtype=np.int32))
        tot["boards"] += 1
        tot["pairs"] += len(z["y"])
        tot["positives"] += int(z["y"].sum())
    names = [f.stem for f in sorted((out / "pairs").glob("*.npz")) if len(np.load(f)["y"])]
    np.savez_compressed(out / "dataset.npz", X=np.concatenate(Xs), y=np.concatenate(Ys), g=np.concatenate(G),
                        names=np.array(names), features=np.array(FEATURES))
    print(json.dumps(dict(tot)))


def main():
    a = sys.argv[1:]
    pos = [x for x in a if not x.startswith("--") and not (a.index(x) > 0 and a[a.index(x) - 1] in ("--limit", "--only", "--jobs"))]
    suite = "--suite" in a
    out = Path(pos[0]) if pos else ROOT / "runs/builder/grouping-model" / ("suite" if suite else "train")
    (out / "labels").mkdir(parents=True, exist_ok=True)
    (out / "pairs").mkdir(parents=True, exist_ok=True)
    if "--merge" in a:
        return merge(out)
    lim = int(a[a.index("--limit") + 1]) if "--limit" in a else 10**9
    jobs_n = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 8
    sids = suite_ids()
    todo = []
    for d in sorted((ROOT / "runs/fixtures").iterdir()):
        p = d / "raw.kicad_pcb"
        if not p.exists() or ((d.name in sids) != suite):
            continue
        if "--only" in a and d.name != a[a.index("--only") + 1]:
            continue
        if (out / "labels" / f"{d.name}.json").exists():
            continue
        todo.append((p, d.name, out))
    todo = todo[:lim]
    res = []
    with Pool(jobs_n) as pool:
        for r in pool.imap_unordered(job, todo):
            res.append(r)
    ok = [r for r in res if "pairs" in r]
    print(json.dumps({"done": len(res), "ok": len(ok), "skipped": sum("skipped" in r for r in res),
                      "errors": sum("error" in r for r in res), "pairs": sum(r["pairs"] for r in ok),
                      "positives": sum(r["positives"] for r in ok)}))


if __name__ == "__main__":
    main()
