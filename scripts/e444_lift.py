"""E444: karabas-nano v65 own run: at each of the 12 ribbon-blocked wires opens, lift copper in a window (3 arms), lay the
crossing net alone, and where the ribbon-only arm lays test room for a via row moving the lifted ribbon runs to the other layer.
usage: python3 scripts/e444_lift.py -> runs/builder/e444/rows.json. Builder script, informational, one run."""
import json, sys, re, math, importlib.util, pathlib
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "scripts", ROOT / "tools"):
    sys.path.insert(0, str(p))
from router.bundle_finish import finish as F  # noqa: E402
from router.learn.viaspot import maze_finisher as MF  # noqa: E402
import pcbnew  # noqa: E402

B = "karabas-nano_karabas-nano-revB"
WD = ROOT / "runs/builder/e398/s2/work" / B
BASE, inp = WD / "routed.kicad_pcb", WD / "input.kicad_pcb"
OUT = ROOT / "runs/builder/e444"
OUT.mkdir(parents=True, exist_ok=True)
MM = 1e6
RAD = 3.0  # window radius around the crossing point (6 mm window)
MF.MAX_EXPAND = 10 ** 9
spec = importlib.util.spec_from_file_location("a", ROOT / "tools/autopsy.py")
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
plan = json.load(open(ROOT / "data/trunks/c82febb9497cd46e.json"))
TR = {s["net"] for s in plan["segments"]}
bb = pcbnew.LoadBoard(str(BASE))
MINW = pcbnew.ToMM(bb.GetDesignSettings().m_TrackMinWidth) + 0.0001
mm = pcbnew.ToMM
d0 = A.autopsy(str(BASE), str(inp))
todo = []
for x in d0["list"]:
    tb = [n for n in x["blockers"] if n in TR]
    if x.get("class") == "wires" and len(tb) >= 2:
        todo.append(x)
print("opens", len(todo), flush=True)


class Fin(MF.Finisher):
    def lay1(self, o, via_cost=MF.VIA_COST):
        k = self.idx.get(o["net"])
        pa = self.A._pad_at(self.pads_of.get(k, ()), *o["a"]); pb = self.A._pad_at(self.pads_of.get(k, ()), *o["b"])
        if k is None or pa is None or pb is None:
            return None
        wd = round(max(o["width"], MINW), 4)
        gr = self.grid(wd)
        sa, sb = self._cells(gr, pa, k), self._cells(gr, pb, k)
        if not sa or not sb:
            return None
        ok = [((gr.full[L] == 0) | (gr.full[L] == k)).tolist() for L in range(self.nl)]
        vok = ((gr.vfull == 0) | (gr.vfull == k)).tolist()
        path = MF.astar(ok, vok, self.nl, sa, sb, via_cost)
        return self._convert(gr, path, 0, 0, pa, pb, wd) if path else None

    def lay(self, o, site=None, via_cost=MF.VIA_COST):
        return self.lay1(o, via_cost) or self.lay1(o, 1)


def segd(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy or 1e-9)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def inwin(t, c, rad=None):
    """track or via has a point within RAD of c"""
    if t.GetClass() == "PCB_VIA":
        p = t.GetPosition(); return math.hypot(p.x / MM - c[0], p.y / MM - c[1]) <= (rad or RAD)
    s, e = t.GetStart(), t.GetEnd()
    return segd(c, (s.x / MM, s.y / MM), (e.x / MM, e.y / MM)) <= (rad or RAD)


def inter(s, t):
    cr = lambda a, b, p: (p[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (p[0] - a[0])
    a, b = s; p, q = t
    return cr(a, b, p) * cr(a, b, q) < 0 and cr(p, q, a) * cr(p, q, b) < 0


def xpt(s, t):
    (x1, y1), (x2, y2) = s; (x3, y3), (x4, y4) = t
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    u = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    return (x1 + u * (x2 - x1), y1 + u * (y2 - y1))


def crossing_point(o):
    """mean point where the pad-to-pad line meets ribbon-net copper (other than o's net)"""
    ab = (tuple(o["a"]), tuple(o["b"])); pts = []
    for t in bb.GetTracks():
        if t.GetClass() == "PCB_VIA" or t.GetNetname() == o["net"] or t.GetNetname() not in TR:
            continue
        s, e = t.GetStart(), t.GetEnd()
        sg = ((s.x / MM, s.y / MM), (e.x / MM, e.y / MM))
        if inter(ab, sg):
            pts.append(xpt(ab, sg))
    if not pts:
        return ((o["a"][0] + o["b"][0]) / 2, (o["a"][1] + o["b"][1]) / 2), 0
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)), len(pts)


ids = {nm: int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "([^"]*)"\)', BASE.read_text(), re.M)}


def lift(tag, pred, c, rad=None):
    """write board with window copper of nets satisfying pred removed (whole segments touching the window); returns
    path, list of lifted records (net, layer name, a, b, width) and lifted vias"""
    dst = OUT / "work" / (tag + ".kicad_pcb")
    dst.parent.mkdir(exist_ok=True)
    bd = pcbnew.LoadBoard(str(BASE)); rec = []; vs = []
    for t in list(bd.GetTracks()):
        if not pred(t.GetNetname()) or not inwin(t, c, rad):
            continue
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition(); vs.append((t.GetNetname(), p.x / MM, p.y / MM))
        else:
            s, e = t.GetStart(), t.GetEnd()
            rec.append((t.GetNetname(), bd.GetLayerName(t.GetLayer()), (s.x / MM, s.y / MM), (e.x / MM, e.y / MM), mm(t.GetWidth())))
        bd.RemoveNative(t)
    pcbnew.SaveBoard(str(dst), bd); F._sidecars(BASE, dst)
    return dst, rec, vs


def runs_of(rec, vs):
    """chain lifted segments of one net on one layer into runs; each run: dict(net, layer, pts, ends)"""
    out = []
    key = lambda p: (round(p[0], 3), round(p[1], 3))
    bynl = {}
    for n, L, a, b, w in rec:
        bynl.setdefault((n, L), []).append((a, b, w))
    for (n, L), segs in bynl.items():
        adj = {}
        for i, (a, b, w) in enumerate(segs):
            adj.setdefault(key(a), []).append(i); adj.setdefault(key(b), []).append(i)
        seen = set()
        for i in range(len(segs)):
            if i in seen:
                continue
            st = [i]; comp = []
            while st:
                j = st.pop()
                if j in seen:
                    continue
                seen.add(j); comp.append(j)
                for e in (segs[j][0], segs[j][1]):
                    st += adj[key(e)]
            cnt = {}
            for j in comp:
                for e in (segs[j][0], segs[j][1]):
                    cnt[key(e)] = cnt.get(key(e), 0) + 1
            ends = [k for k, v in cnt.items() if v == 1]
            out.append({"net": n, "layer": L, "segs": [segs[j] for j in comp], "ends": ends})
    return out


def viaroom(Fn, rn, vs, o, res):
    """can this run move to the other layer? returns (ok, reason)"""
    names = list(Fn.b["layers"]); k = Fn.idx.get(rn["net"])
    L = names.index(rn["layer"]); L2 = (L + 1) % Fn.nl if Fn.nl == 2 else None
    if L2 is None or k is None:
        return False, "no other layer"
    bad = []
    for a, b, w in rn["segs"]:
        gr = Fn.grid(round(max(w, MINW), 4))
        n = max(1, int(math.dist(a, b) / 0.1))
        for i in range(n + 1):
            x, y = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
            cy, cx = gr.cell(x, y)
            if not (0 <= cy < gr.H and 0 <= cx < gr.W):
                continue
            v = gr.full[L2][cy, cx]
            if v not in (0, k):
                bad.append(("copper", int(v)))
                break
        if res:  # the laid crossing net on the new layer
            for l2, ax, ay, bx, by in res["segs"]:
                if names[l2] if isinstance(l2, int) else l2 == names[L2]:
                    pass
    reasons = set(b[0] for b in bad)
    if bad:
        return False, "other-layer copper under the run (%d spots)" % len(bad)
    # crossing net laid on L2 must clear the moved run
    if res:
        hw = [w for _, _, w in rn["segs"]][0] / 2 + res["w"] / 2 + Fn.rules["clearance"]
        for l2, ax, ay, bx, by in res["segs"]:
            if l2 != L2:
                continue
            for a, b, w in rn["segs"]:
                for pa in (a, b):
                    if segd(pa, (ax, ay), (bx, by)) < hw:
                        return False, "moved run hits the laid crossing net"
                for pa in ((ax, ay), (bx, by)):
                    if segd(pa, a, b) < hw:
                        return False, "moved run hits the laid crossing net"
    # vias at run ends that join non-lifted copper
    nv = 0
    for e in rn["ends"]:
        if any(math.hypot(e[0] - v[1], e[1] - v[2]) < 0.05 for v in vs if v[0] == rn["net"]):
            continue
        nv += 1
        gr = Fn.grid(round(max(rn["segs"][0][2], MINW), 4))
        cy, cx = gr.cell(*e)
        if not (0 <= cy < gr.H and 0 <= cx < gr.W) or gr.vfull[cy, cx] not in (0, k):
            return False, "no via room at run end (%.2f,%.2f)" % e
    return True, "ok, %d vias" % nv


rows = []
for o in todo:
    c, ncross = crossing_point(o)
    row = {"net": o["net"], "centre": [round(c[0], 2), round(c[1], 2)], "crossings": ncross,
           "len_mm": round(math.dist(o["a"], o["b"]), 1), "arms": {}}
    arms = {"ribbon": lambda n, o=o: n in TR and n != o["net"],
            "other": lambda n, o=o: n not in TR and n != o["net"],
            "all": lambda n, o=o: n != o["net"],
            "ribbon10": lambda n, o=o: n in TR and n != o["net"],
            "all10": lambda n, o=o: n != o["net"]}
    for an, pred in arms.items():
        tag = "%s_%s" % (o["net"].strip("/~{}").replace("/", "_"), an)
        dst, rec, vs = lift(tag, pred, c, 10.0 if an.endswith("10") else None)
        Fn = Fin(str(dst), str(inp))
        res = Fn.lay(o)
        a = {"lifted_segs": len(rec), "lifted_vias": len(vs), "lifted_nets": sorted({r[0] for r in rec})}
        a["lays"] = bool(res)
        if res:
            a["vias_in_path"] = len(res["vias"])
            a["path_mm"] = round(sum(math.dist((s[1], s[2]), (s[3], s[4])) for s in res["segs"]), 1)
            a["through_window"] = any(segd(c, (s[1], s[2]), (s[3], s[4])) < RAD for s in res["segs"])
        if an.startswith("ribbon") and res:
            rr = runs_of(rec, vs); fits = []
            for rn in rr:
                ok, why = viaroom(Fn, rn, vs, o, res)
                fits.append({"net": rn["net"], "layer": rn["layer"], "ok": ok, "why": why})
            a["runs"] = fits
            a["row_fits_all"] = all(f["ok"] for f in fits) if fits else None
            a["row_fits_n"] = [sum(f["ok"] for f in fits), len(fits)]
        row["arms"][an] = a
        print(o["net"], an, a["lays"], a.get("row_fits_n"), flush=True)
    rows.append(row)
json.dump(rows, open(OUT / "rows.json", "w"), indent=1)
