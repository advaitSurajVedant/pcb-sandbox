"""E479 s1 (measure only, no job): length and angle of wire-blocked opens vs the nets that block them, and the
designer boards' same-group vs cross-group crossings. Writes runs/builder/e479/s1.json and s1.md."""
import importlib.util
import json
import math
import statistics
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = A
spec.loader.exec_module(A)

RUNS = [("fr-keepout@v65-e14-c3", None), ("fr-keepout@v64-e14-c3", "Aleste")]
OUT = ROOT / "runs/builder/e479"


def grp(dx, dy):
    a = math.degrees(math.atan2(dy, dx)) % 180.0
    return int(((a + 22.5) % 180.0) // 45)


def mst(pts):
    """Prim over points -> list of (i, j)."""
    n = len(pts)
    if n < 2:
        return []
    P = np.array(pts)
    best = np.full(n, np.inf)
    frm = np.full(n, -1)
    used = np.zeros(n, bool)
    best[0] = 0
    edges = []
    for _ in range(n):
        u = int(np.argmin(np.where(used, np.inf, best)))
        used[u] = True
        if frm[u] >= 0:
            edges.append((int(frm[u]), u))
        d = np.hypot(P[:, 0] - P[u, 0], P[:, 1] - P[u, 1])
        m = (~used) & (d < best)
        best[m] = d[m]
        frm[m] = u
    return edges


def net_lines(b):
    by = {}
    for p in b["pads"]:
        if p[7]:
            by.setdefault(b["nets"][p[7]], []).append((p[0], p[1]))
    out = {}
    for n, pts in by.items():
        pts = list(dict.fromkeys(pts))
        out[n] = [(pts[i][0], pts[i][1], pts[j][0], pts[j][1]) for i, j in mst(pts)]
    return out


def net_stats(b, lines):
    """per net: mean connection length (pad MST), dominant angle group of its tracks (length weighted)."""
    hist = {}
    for t in b["tracks"]:
        L = math.hypot(t[2] - t[0], t[3] - t[1])
        if L > 0 and t[6]:
            h = hist.setdefault(b["nets"][t[6]], [0.0] * 4)
            h[grp(t[2] - t[0], t[3] - t[1])] += L
    st = {}
    for n, ls in lines.items():
        if not ls:
            continue
        lens = [math.hypot(l[2] - l[0], l[3] - l[1]) for l in ls]
        h = hist.get(n)
        if not h or sum(h) == 0:
            h = [0.0] * 4
            for l, L in zip(ls, lens):
                h[grp(l[2] - l[0], l[3] - l[1])] += L
        st[n] = {"len": statistics.mean(lens), "grp": max(range(4), key=lambda i: h[i])}
    return st


def crossing_rates(lines_by_net):
    segs, net, g = [], [], []
    for n, ls in lines_by_net.items():
        for l in ls:
            if math.hypot(l[2] - l[0], l[3] - l[1]) > 0:
                segs.append(l)
                net.append(n)
                g.append(grp(l[2] - l[0], l[3] - l[1]))
    S = np.array(segs)
    nid = np.array([hash(n) for n in net])
    G = np.array(g)
    x1, y1, x2, y2 = (S[:, i][:, None] for i in range(4))
    X1, Y1, X2, Y2 = (S[:, i][None, :] for i in range(4))

    def orient(ax, ay, bx, by, cx, cy):
        return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    d1 = orient(x1, y1, x2, y2, X1, Y1)
    d2 = orient(x1, y1, x2, y2, X2, Y2)
    d3 = orient(X1, Y1, X2, Y2, x1, y1)
    d4 = orient(X1, Y1, X2, Y2, x2, y2)
    X = (d1 * d2 < 0) & (d3 * d4 < 0)
    diffnet = nid[:, None] != nid[None, :]
    same = G[:, None] == G[None, :]
    iu = np.triu(np.ones(X.shape, bool), 1)
    ps = int((diffnet & same & iu).sum())
    pc = int((diffnet & ~same & iu).sum())
    cs = int((X & diffnet & same & iu).sum())
    cc = int((X & diffnet & ~same & iu).sum())
    return {"lines": len(segs), "pairs_same": ps, "pairs_cross": pc, "cross_same": cs, "cross_cross": cc,
            "rate_same": cs / ps if ps else None, "rate_cross": cc / pc if pc else None}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows, drows = [], []
    for run, only in RUNS:
        d = ROOT / "runs/autopsy" / run / "dev-v2-rs2"
        for jf in sorted(d.glob("pcbench__*.json")):
            j = json.load(open(jf))
            if only and only not in jf.name:
                continue
            opens = [o for o in j["list"] if o["class"] == "wires"]
            if not opens:
                continue
            b = A.parse_board(ROOT / j["routed"])
            lines = net_lines(b)
            st = net_stats(b, lines)
            for o in opens:
                L = o["length"]
                og = grp(o["b"][0] - o["a"][0], o["b"][1] - o["a"][1])
                bl = [x for x in o["blockers"] if x in st and x != o["net"]]
                blp = [x for x in bl if not A._is_power(x)]
                rec = {"board": j["board"].replace("pcbench__", ""), "run": run, "net": o["net"], "len": L, "grp": og,
                       "n_block": len(bl), "n_block_sig": len(blp),
                       "longer": sum(st[x]["len"] > L for x in bl), "longer_sig": sum(st[x]["len"] > L for x in blp),
                       "other_grp": sum(st[x]["grp"] != og for x in bl), "other_grp_sig": sum(st[x]["grp"] != og for x in blp)}
                rows.append(rec)
            key = j["board"].replace("pcbench__", "")
            if j.get("designer") and Path(j["designer"]).exists():
                db = A.parse_board(j["designer"])
                dl = {n: l for n, l in net_lines(db).items() if not A._is_power(n)}
                r = crossing_rates(dl)
                r["board"] = key
                drows.append(r)
    res = {"opens": len(rows), "designer": drows}
    for tag, nb, lo, og in (("all", "n_block", "longer", "other_grp"), ("signal", "n_block_sig", "longer_sig", "other_grp_sig")):
        use = [r for r in rows if r[nb] > 0]
        res[tag] = {
            "opens_with_blockers": len(use),
            "share_longer_majority": sum(r[lo] * 2 > r[nb] for r in use) / max(1, len(use)),
            "share_longer_any": sum(r[lo] > 0 for r in use) / max(1, len(use)),
            "share_longer_pairs": sum(r[lo] for r in use) / max(1, sum(r[nb] for r in use)),
            "share_othergrp_majority": sum(r[og] * 2 > r[nb] for r in use) / max(1, len(use)),
            "share_othergrp_any": sum(r[og] > 0 for r in use) / max(1, len(use)),
            "share_othergrp_pairs": sum(r[og] for r in use) / max(1, sum(r[nb] for r in use)),
        }
    tot = {k: sum(r[k] for r in drows) for k in ("pairs_same", "pairs_cross", "cross_same", "cross_cross")}
    tot["rate_same"] = tot["cross_same"] / max(1, tot["pairs_same"])
    tot["rate_cross"] = tot["cross_cross"] / max(1, tot["pairs_cross"])
    res["designer_total"] = tot
    res["rows"] = rows
    json.dump(res, open(OUT / "s1.json", "w"), indent=1)
    md = ["# E479 s1 measured (informational)", "", "Per board: wires-cause opens, share (majority of blockers) longer / other group.", "",
          "| board | opens | blocked by longer (maj) | blocked by other group (maj) |", "|---|---|---|---|"]
    for key in sorted({r["board"] for r in rows}):
        rs = [r for r in rows if r["board"] == key and r["n_block"] > 0]
        if rs:
            md.append(f"| {key} | {len(rs)} | {sum(r['longer'] * 2 > r['n_block'] for r in rs)} | "
                      f"{sum(r['other_grp'] * 2 > r['n_block'] for r in rs)} |")
    md += ["", "Shares: " + json.dumps({k: res[k] for k in ("all", "signal")}), "",
           "Designer crossing rates (per pair, power nets excluded): " + json.dumps(tot),
           "", "| board | lines | rate same-group | rate cross-group |", "|---|---|---|---|"]
    for r in drows:
        fm = lambda v: "n/a" if v is None else f"{v:.4f}"
        md.append(f"| {r['board']} | {r['lines']} | {fm(r['rate_same'])} | {fm(r['rate_cross'])} |")
    (OUT / "s1.md").write_text("\n".join(md) + "\n")
    print(json.dumps({"opens": len(rows), "all": res["all"], "signal": res["signal"], "designer_total": tot}, indent=0)[:1800])


main()
