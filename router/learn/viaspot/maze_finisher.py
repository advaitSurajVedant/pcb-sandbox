"""E251: own-search finisher. Lays each via-cause open of a finished board with our own two-layer grid search (A*) against
all copper already there (and the paths laid so far), then checks the batch with one DRC, drops nets with new errors, repeats.
Arms: A = free search with a via cost; M = path forced through the E242 model's layer-change spot; R = through a random legal spot.
Run:  uv run python router/learn/viaspot/maze_finisher.py --arm A --out runs/builder/e251/A [--limit N]
Standalone; no flag; nothing imports it."""
from __future__ import annotations

import argparse
import heapq
import json
import math
import os
import re
import shutil
import sys
import time
import uuid
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

AUT = ROOT / "runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json"
EV = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0"
VIA_COST = 10.0   # cells
MARGINS = (8.0, 20.0)   # mm around the open's pin box
MAX_EXPAND = 400000
HOLE_CLR = os.environ.get("PCB_E571_HOLE_CLR", "0") == "1"   # E571: grid keeps each drilled hole's clearance (board rule, pad's own if larger)
FINE = False   # E269 round 4: grid pitch = a quarter of the track pitch (width + clearance), not the board default


def astar(ok, vok, nl, starts, goals, via_cost=VIA_COST, forbid=None, via_only_at=None):
    """ok[L]: 2-D bool lists (True = a wire centre may be here); vok: 2-D bool (a via may be here).
    starts/goals: sets of (L, y, x). Returns the cell path [(L, y, x)] or None."""
    H, W = len(vok), len(vok[0])
    gl = list(goals)
    if not gl or not starts:
        return None
    gys = [g[1] for g in gl]
    gxs = [g[2] for g in gl]
    gy, gx = sum(gys) / len(gys), sum(gxs) / len(gxs)
    gset = set(gl)

    def h(y, x):
        dy, dx = abs(y - gy), abs(x - gx)
        return max(dy, dx) + 0.414 * min(dy, dx)
    dist, par, heap = {}, {}, []
    for s in starts:
        dist[s] = 0.0
        heapq.heappush(heap, (h(s[1], s[2]), 0.0, s))
    nb = ((0, 1, 1.0), (1, 0, 1.0), (0, -1, 1.0), (-1, 0, 1.0), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414))
    n = 0
    while heap:
        f, g, cur = heapq.heappop(heap)
        if g > dist.get(cur, 1e18):
            continue
        if cur in gset:
            path = [cur]
            while cur in par:
                cur = par[cur]
                path.append(cur)
            return path[::-1]
        n += 1
        if n > MAX_EXPAND:
            return None
        L, y, x = cur
        okL = ok[L]
        for dy, dx, c in nb:
            yy, xx = y + dy, x + dx
            if not (0 <= yy < H and 0 <= xx < W) or not okL[yy][xx]:
                continue
            if dy and dx and not (okL[y][xx] and okL[yy][x]):
                continue
            if forbid is not None and (L, yy, xx) in forbid:
                continue
            nxt = (L, yy, xx)
            ng = g + c
            if ng < dist.get(nxt, 1e18):
                dist[nxt] = ng
                par[nxt] = cur
                heapq.heappush(heap, (ng + h(yy, xx), ng, nxt))
        if vok[y][x] and (via_only_at is None or (y, x) == via_only_at):
            for L2 in range(len(ok)):
                if L2 == L or not ok[L2][y][x]:
                    continue
                if forbid is not None and (L2, y, x) in forbid:
                    continue
                nxt = (L2, y, x)
                ng = g + via_cost
                if ng < dist.get(nxt, 1e18):
                    dist[nxt] = ng
                    par[nxt] = cur
                    heapq.heappush(heap, (ng + h(y, x), ng, nxt))
    return None


class Finisher:
    def __init__(self, routed, inp):
        from router.learn.viaspot import stage as S
        from router.finish import grouped_vias as G
        self.S = S
        self.A = A = S._autopsy()
        self.routed, self.inp = Path(routed), Path(inp)
        self.b = b = A.parse_board(str(routed))
        rules = dict(A.board_rules(str(inp), None, routed=b))
        rules["clearance"] = G.effective_clearance(str(routed), str(inp), rules["clearance"])
        self.rules = rules
        self.nl = len(b["layers"])
        self.idx = {n: i for i, n in enumerate(b["nets"])}
        self.pads_of = {}
        for p in b["pads"]:
            if p[7]:
                self.pads_of.setdefault(p[7], []).append(p)
        import collections
        cnt = collections.Counter((v[2], v[3]) for v in b["vias"])
        self.vsize, self.vdrill = cnt.most_common(1)[0][0] if cnt else (rules["via"], 0.3)
        self.grids = {}
        self.holes = []
        if HOLE_CLR:
            from router.learn.viaspot import hole_clear as H
            self.H = H
            self.holes = H.holes(A, Path(routed).read_text(), H.board_hole_clearance(inp))

    def grid(self, w):
        if w not in self.grids:
            t = time.time()
            pitch = max(0.04, (w + self.rules["clearance"]) / 4) if FINE else None
            self.grids[w] = self.A.Grid(self.b, self.rules["clearance"], w, max(self.rules["via"], self.vsize),
                                        self.rules["edge_clearance"], pitch=pitch)
            if self.holes:
                self.H.paint(self.grids[w], self.holes, w, max(self.rules["via"], self.vsize), self.idx)
            print("grid w=%.3f %.1fs g=%.3f" % (w, time.time() - t, self.grids[w].g), flush=True)
        return self.grids[w]

    # -- painting a laid path into every grid
    def paint(self, net, w, segs, vias):
        for gw, gr in self.grids.items():
            for L, ax, ay, bx, by in segs:
                gr._capsule([gr.full[L]], net, ax, ay, bx, by, w / 2 + gr.clr + gw / 2)
                gr._capsule([gr.vfull], net, ax, ay, bx, by, w / 2 + gr.clr + self.vsize / 2)
            for x, y in vias:
                gr._disk([gr.full[L] for L in range(self.nl)], net, x, y, self.vsize / 2 + gr.clr + gw / 2)
                gr._disk([gr.vfull], net, x, y, self.vsize / 2 + gr.clr + self.vsize / 2)

    def _cells(self, gr, p, k):
        """Start/goal cells of a pad: the cell nearest its centre on each of its layers that a wire of net k may use."""
        out = set()
        gy, gx = gr.cell(p[0], p[1])
        for L in range(self.nl):
            if not p[6] & (1 << L):
                continue
            for r in range(0, 4):
                hit = None
                for dy in range(-r, r + 1):
                    for dx in range(-r, r + 1):
                        if max(abs(dy), abs(dx)) != r:
                            continue
                        y, x = gy + dy, gx + dx
                        if 0 <= y < gr.H and 0 <= x < gr.W and gr.full[L][y, x] in (0, k):
                            hit = (L, y, x)
                            break
                    if hit:
                        break
                if hit:
                    out.add(hit)
                    break
        return out

    def lay(self, o, site=None, via_cost=VIA_COST):
        """Search one open. Returns {"segs", "vias"} (mm) or None."""
        b, A = self.b, self.A
        k = self.idx.get(o["net"])
        if k is None:
            return None
        pa = A._pad_at(self.pads_of.get(k, ()), *o["a"])
        pb = A._pad_at(self.pads_of.get(k, ()), *o["b"])
        if pa is None or pb is None:
            return None
        w = round(o["width"], 3)
        gr = self.grid(w)
        sa, sb = self._cells(gr, pa, k), self._cells(gr, pb, k)
        if not sa or not sb:
            return None
        for m in MARGINS:
            x0, x1 = min(o["a"][0], o["b"][0]) - m, max(o["a"][0], o["b"][0]) + m
            y0, y1 = min(o["a"][1], o["b"][1]) - m, max(o["a"][1], o["b"][1]) + m
            cy0, cx0 = gr.cell(x0, y0)
            cy1, cx1 = gr.cell(x1, y1)
            cy0, cy1, cx0, cx1 = min(cy0, cy1), max(cy0, cy1) + 1, min(cx0, cx1), max(cx0, cx1) + 1
            ok = [((gr.full[L][cy0:cy1, cx0:cx1] == 0) | (gr.full[L][cy0:cy1, cx0:cx1] == k)).tolist() for L in range(self.nl)]
            vok = ((gr.vfull[cy0:cy1, cx0:cx1] == 0) | (gr.vfull[cy0:cy1, cx0:cx1] == k)).tolist()
            loc = lambda cs: {(L, y - cy0, x - cx0) for L, y, x in cs if cy0 <= y < cy1 and cx0 <= x < cx1}
            st, gl = loc(sa), loc(sb)
            if not st or not gl:
                continue
            if site is None:
                path = astar(ok, vok, self.nl, st, gl, via_cost)
            else:
                path = self._through(ok, vok, st, gl, gr, site, cy0, cx0, via_cost)
            if path:
                return self._convert(gr, path, cy0, cx0, pa, pb, w)
        return None

    def _through(self, ok, vok, st, gl, gr, site, cy0, cx0, via_cost):
        sy, sx = gr.cell(site[0], site[1])   # site = (x, y)
        sy, sx = sy - cy0, sx - cx0
        if not (0 <= sy < len(vok) and 0 <= sx < len(vok[0])) or not vok[sy][sx]:
            return None
        cands = {(L, sy, sx) for L in range(self.nl) if ok[L][sy][sx]}
        if len(cands) < 2:
            return None
        p1 = astar(ok, vok, self.nl, st, cands, via_cost)
        if not p1:
            return None
        L1 = p1[-1][0]
        forbid = set()
        for L, y, x in p1:
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    if max(abs(dy), abs(dx), 0) and (abs(y + dy - sy) > 3 or abs(x + dx - sx) > 3):
                        forbid.add((L, y + dy, x + dx))
        best = None
        for L2 in range(self.nl):
            if L2 == L1 or (L2, sy, sx) not in cands:
                continue
            p2 = astar(ok, vok, self.nl, {(L2, sy, sx)}, gl, via_cost, forbid)
            if p2 and (best is None or len(p2) < len(best)):
                best = p2
        if not best:
            return None
        return p1 + best   # (L1 at spot) then (L2 at spot): a layer change at the spot cell

    def _convert(self, gr, path, cy0, cx0, pa, pb, w):
        pts = [(L, gr.x0 + (x + cx0) * gr.g, gr.y0 + (y + cy0) * gr.g) for L, y, x in path]
        segs, vias = [], []
        cur = [pts[0]]
        runs = []
        for q in pts[1:]:
            if q[0] != cur[-1][0]:
                runs.append(cur)
                vias.append((q[1], q[2]))
                cur = [q]
            else:
                cur.append(q)
        runs.append(cur)
        # make the ends exact: wire starts at pad A centre, ends at pad B centre
        runs[0].insert(0, (runs[0][0][0], pa[0], pa[1]))
        runs[-1].append((runs[-1][-1][0], pb[0], pb[1]))
        for run in runs:
            L = run[0][0]
            pl = [(run[0][1], run[0][2])]
            for i in range(1, len(run)):
                x, y = run[i][1], run[i][2]
                if i + 1 < len(run):
                    nx, ny = run[i + 1][1], run[i + 1][2]
                    px, py = pl[-1]
                    if abs((x - px) * (ny - y) - (y - py) * (nx - x)) < 1e-9 and (x - px) * (nx - x) + (y - py) * (ny - y) > 0:
                        continue
                pl.append((x, y))
            for i in range(len(pl) - 1):
                if abs(pl[i][0] - pl[i + 1][0]) + abs(pl[i][1] - pl[i + 1][1]) > 1e-6:
                    segs.append((L, pl[i][0], pl[i][1], pl[i + 1][0], pl[i + 1][1]))
        return {"segs": segs, "vias": vias, "w": w}


def lines_for(F, txt_ids, net, res):
    ls, ids = [], []
    names = F.b["layers"]
    for L, ax, ay, bx, by in res["segs"]:
        u = str(uuid.uuid4())
        ids.append(u)
        ls.append('\t(segment (start %.4f %.4f) (end %.4f %.4f) (width %s) (layer "%s") (net %d) (uuid "%s"))\n'
                  % (ax, ay, bx, by, res["w"], names[L], txt_ids[net], u))
    for x, y in res["vias"]:
        u = str(uuid.uuid4())
        ids.append(u)
        ls.append('\t(via (at %.4f %.4f) (size %s) (drill %s) (layers "F.Cu" "B.Cu") (net %d) (uuid "%s"))\n'
                  % (x, y, F.vsize, F.vdrill, txt_ids[net], u))
    return ls, ids


def write(base, dst, chunks):
    txt = Path(base).read_text()
    i = txt.rstrip().rfind(")")
    Path(dst).write_text(txt[:i].rstrip("\n") + "\n" + "".join("".join(c) for c in chunks) + ")\n")
    for ext in (".kicad_pro", ".kicad_dru"):
        if Path(base).with_suffix(ext).exists():
            shutil.copyfile(Path(base).with_suffix(ext), Path(dst).with_suffix(ext))


def bad_uuids(report):
    out = {}
    for sec in ("violations",):
        for v in report.get(sec) or []:
            if sec == "violations" and v.get("severity") == "warning":
                continue
            for it in v.get("items") or []:
                out.setdefault(it.get("uuid"), v.get("type"))
    return out


def run(arm, out, limit=None, seed=0):
    from router.fr_keepout import last_pass
    t0 = time.time()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    routed, inp = EV / "routed.kicad_pcb", EV / "fr-work/input.kicad_pcb"
    d = json.load(open(AUT))
    opens = [o for o in d["list"] if o["class"] == "via"]
    if limit:
        opens = opens[:limit]
    F = Finisher(routed, inp)
    sites = {}
    if arm in "MR":
        from router.learn.viaspot import finisher as FIN
        ss = F.S.model_sites(routed, inp, opens) if arm == "M" else FIN.random_sites(routed, inp, opens, seed)
        for s in ss:
            sites[(s["net"], tuple(s["open_a"]), tuple(s["open_b"]))] = (s["x"], s["y"])
        print("sites", len(sites), "of", len(opens), "%.0fs" % (time.time() - t0), flush=True)
    txt = routed.read_text()
    ids = {nm: int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "([^"]*)"\)', txt, re.M)}
    # lay in order of length, shortest first, painting as we go
    order = sorted(opens, key=lambda o: o["length"])
    laid, found = [], 0
    for o in order:
        site = None
        if arm in "MR":
            site = sites.get((o["net"], tuple(o["a"]), tuple(o["b"])))
            if site is None:
                continue
        try:
            res = F.lay(o, site)
        except Exception as e:  # noqa: BLE001
            print("err", o["net"], type(e).__name__, e, flush=True)
            res = None
        if not res:
            continue
        found += 1
        F.paint(F.idx[o["net"]], res["w"], res["segs"], res["vias"])
        ls, uu = lines_for(F, ids, o["net"], res)
        laid.append({"o": o, "lines": ls, "uuids": uu, "nvia": len(res["vias"])})
    t_search = time.time() - t0
    print("found %d of %d in %.0fs" % (found, len(opens), t_search), flush=True)
    before, _, bt0 = last_pass._score(routed, inp)
    info = {"arm": arm, "opens": len(opens), "found": found, "search_s": round(t_search), "before": list(before), "rounds": []}
    cand = out / "cand.kicad_pcb"
    keep = list(laid)
    for rnd in range(3):
        write(routed, cand, [x["lines"] for x in keep])
        after, report, bt1 = last_pass._score(cand, inp)
        new_types = sorted(t for t, n in bt1.items() if n > bt0.get(t, 0))
        bad = bad_uuids(report)
        drop = [x for x in keep if any(u in bad for u in x["uuids"])]
        info["rounds"].append({"laid": len(keep), "after": list(after), "new_types": new_types, "dropped": len(drop)})
        print(info["rounds"][-1], flush=True)
        if after[0] <= before[0] and after[2] <= before[2] and not new_types:
            break
        if not drop:
            break
        keep = [x for x in keep if x not in drop]
    else:
        pass
    write(routed, cand, [x["lines"] for x in keep])
    after, _, bt1 = last_pass._score(cand, inp)
    new_types = sorted(t for t, n in bt1.items() if n > bt0.get(t, 0))
    info.update(kept=len(keep), after=list(after), new_shorts=max(0, after[0] - before[0]),
                new_errors=max(0, after[2] - before[2]), new_types=new_types,
                opens_closed=before[1] - after[1], vias_laid=sum(x["nvia"] for x in keep), s=round(time.time() - t0))
    info["legal"] = bool(after[0] <= before[0] and after[2] <= before[2] and not new_types)
    (out / "info.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info)[:1200])
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", default="A", choices=list("AMR"))
    ap.add_argument("--out", default="runs/builder/e251/A")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    run(a.arm, a.out, a.limit or None, a.seed)
