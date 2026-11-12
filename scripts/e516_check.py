"""E516 step 2 checker: the same code on (own) our lay and (designer) the designer's copper of the same bundles.
Writes runs/builder/e516/s2/check.json and prints the table. The designer file is read ONLY here."""
import json, math, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.argv = sys.argv[:1]
import e516_lay as L  # noqa: E402  (bare-board parse, pad_gap_pt, bundles)

ROOT, OUT = L.ROOT, L.OUT
DES = ROOT / "runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb"
CLR, EPS = L.CLR, 0.005
B, bun = L.B, L.bun
nid = {nm: i for i, nm in enumerate(B["nets"])}
LAY = {"F.Cu": 0, "B.Cu": 1, "Front": 0, "Back": 1}


def designer_copper():
    t = DES.read_text()
    names = {int(n): (s or s2) for n, s, s2 in re.findall(r'\(net (\d+) (?:"([^"]*)"|([^\s()"]+))\)', t)}
    segs = [dict(x1=float(a), y1=float(b), x2=float(c), y2=float(d), w=float(w), layer=LAY.get(l.strip('"'), 0), net=names.get(int(n), ""))
            for a, b, c, d, w, l, n in re.findall(
                r'\(segment \(start ([\d.-]+) ([\d.-]+)\) \(end ([\d.-]+) ([\d.-]+)\) \(width ([\d.]+)\) \(layer "?([\w.]+)"?\) \(net (\d+)\)', t)]
    vias = [dict(x=float(x), y=float(y), size=float(s), net=names.get(int(n), ""))
            for x, y, s, n in re.findall(r'\(via \(at ([\d.-]+) ([\d.-]+)\) \(size ([\d.]+)\)(?: \(drill [\d.]+\))? \(layers [^)]*\) \(net (\d+)\)', t)]
    return segs, vias


def pdist(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / L2))
    return math.hypot(px - a[0] - t * dx, py - a[1] - t * dy)


def ccw(a, b, c):
    return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])


def cross(a, b, c, d):
    return ccw(a, c, d) * ccw(b, c, d) < 0 and ccw(a, b, c) * ccw(a, b, d) < 0


def sdist(s, t):
    a, b, c, d = (s["x1"], s["y1"]), (s["x2"], s["y2"]), (t["x1"], t["y1"]), (t["x2"], t["y2"])
    if cross(a, b, c, d):
        return 0.0
    return min(pdist(*a, c, d), pdist(*b, c, d), pdist(*c, a, b), pdist(*d, a, b))


def pad_hit_seg(s, pads):
    a, b = (s["x1"], s["y1"]), (s["x2"], s["y2"])
    Ln = math.hypot(b[0] - a[0], b[1] - a[1])
    k = max(1, int(Ln / 0.1))
    xs, ys = sorted((a[0], b[0])), sorted((a[1], b[1]))
    for p in pads:
        if (p[6] >> s["layer"]) & 1 == 0 or p[7] == nid.get(s["net"], -2):
            continue
        r = max(p[2], p[3]) / 2 + 1.0
        if p[0] < xs[0] - r or p[0] > xs[1] + r or p[1] < ys[0] - r or p[1] > ys[1] + r:
            continue
        for i in range(k + 1):
            x, y = a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k
            if L.pad_gap_pt(p, x, y) < CLR + s["w"] / 2 - EPS:
                return True
    return False


def mst_edges(net_idx):
    pts = [(p[0], p[1]) for p in B["pads"] if p[7] == net_idx]
    if len(pts) < 2:
        return []
    inn, edges = {0}, []
    d = {i: (math.hypot(pts[i][0] - pts[0][0], pts[i][1] - pts[0][1]), 0) for i in range(1, len(pts))}
    while d:
        i = min(d, key=lambda k: d[k][0])
        edges.append((pts[d[i][1]], pts[i]))
        del d[i]
        for j in d:
            dd = math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
            if dd < d[j][0]:
                d[j] = (dd, i)
    return edges


MST = {}
for i, nm in enumerate(B["nets"]):
    if nm and sum(1 for p in B["pads"] if p[7] == i) <= 20:
        MST[nm] = mst_edges(i)


def crossers(poly_segs, own):
    n = 0
    for nm, edges in MST.items():
        if nm in own:
            continue
        hit = False
        for (e0, e1) in edges:
            for s in poly_segs:
                if cross(e0, e1, (s["x1"], s["y1"]), (s["x2"], s["y2"])):
                    hit = True
                    break
            if hit:
                break
        n += hit
    return n


def metrics(bi, tr, vi, all_tr, all_vi, des=None):
    b = bun[bi]
    own = set(b["nets"])
    mine = [t for t in tr if t["net"] in own]
    myv = [v for v in vi if v["net"] in own]
    mm = sum(math.hypot(t["x2"] - t["x1"], t["y2"] - t["y1"]) for t in mine)
    pad_hits = sum(1 for t in mine if pad_hit_seg(t, B["pads"]))
    pad_hits += sum(1 for v in myv if any(p[7] != nid.get(v["net"], -2) and L.pad_gap_pt(p, v["x"], v["y"]) < CLR + v["size"] / 2 - EPS
                                          and abs(p[0] - v["x"]) < 3 and abs(p[1] - v["y"]) < 3 for p in B["pads"]))

    def hits(others_tr, others_vi, same_set):
        n = 0
        for t in mine:
            for u in others_tr:
                if u["net"] == t["net"] or u["layer"] != t["layer"] or (same_set and id(u) <= id(t)):
                    continue
                if abs(u["x1"] - t["x1"]) > 60 and False:
                    continue
                if min(u["x1"], u["x2"]) - 2 > max(t["x1"], t["x2"]) or max(u["x1"], u["x2"]) + 2 < min(t["x1"], t["x2"]) \
                        or min(u["y1"], u["y2"]) - 2 > max(t["y1"], t["y2"]) or max(u["y1"], u["y2"]) + 2 < min(t["y1"], t["y2"]):
                    continue
                if sdist(t, u) - (t["w"] + u["w"]) / 2 < CLR - EPS:
                    n += 1
        for v in others_vi:
            for t in mine:
                if v["net"] != t["net"] and pdist(v["x"], v["y"], (t["x1"], t["y1"]), (t["x2"], t["y2"])) - t["w"] / 2 - v["size"] / 2 < CLR - EPS:
                    n += 1
        return n

    self_hits = hits([t for t in mine], myv, True)
    other_tr = [t for t in all_tr if t["net"] not in own]
    other_vi = [v for v in all_vi if v["net"] not in own]
    cross_hits = hits(other_tr, other_vi, False)
    # crossers: median wire's copper as the corridor
    med = sorted(own)[len(own) // 2]
    poly = [t for t in mine if t["net"] == med]
    cr = crossers(poly, own)
    row = dict(bundle=f'{b["a"]}-{b["b"]}', bi=bi, wires=b["wires"], mm=round(mm), vias=len(myv), pad_hits=pad_hits,
               self_hits=self_hits, cross_hits=cross_hits, crossers=cr)
    if des is not None:
        near = tot = 0.0
        for t in mine:
            Ln = math.hypot(t["x2"] - t["x1"], t["y2"] - t["y1"])
            k = max(1, int(Ln / 0.5))
            for i in range(k):
                x, y = t["x1"] + (t["x2"] - t["x1"]) * (i + .5) / k, t["y1"] + (t["y2"] - t["y1"]) * (i + .5) / k
                tot += Ln / k
                if any(pdist(x, y, (d["x1"], d["y1"]), (d["x2"], d["y2"])) <= 1.0 for d in des if d["net"] == t["net"]):
                    near += Ln / k
        row["pct_within_1mm_of_designer"] = round(100 * near / tot) if tot else None
    return row


def main():
    dsegs, dvias = designer_copper()
    lay = json.load(open(OUT / "lay.json"))
    ok = [r for r in lay if r["ok"]]
    otr = [t for r in ok for t in r["tracks"]]
    ovi = [v for r in ok for v in r["vias"]]
    rows = []
    for bi in L.BLOCKING:
        b = bun[bi]
        r = next((x for x in lay if x["bi"] == bi), None)
        if r and r["ok"]:
            m = metrics(bi, otr, ovi, otr, ovi, dsegs)
            m["built_from"] = "own"
            m["inversions"] = r["inversions"]
            rows.append(m)
        else:
            rows.append(dict(bundle=f'{b["a"]}-{b["b"]}', bi=bi, built_from="own", not_laid=(r or {}).get("why", "not run")))
        d = metrics(bi, dsegs, dvias, [t for t in dsegs if t["net"] in set(sum((bun[k]["nets"] for k in L.BLOCKING), []))],
                    [v for v in dvias if v["net"] in set(sum((bun[k]["nets"] for k in L.BLOCKING), []))])
        d["built_from"] = "designer"
        rows.append(d)
    json.dump(rows, open(OUT / "check.json", "w"), indent=1)
    keys = ["bundle", "built_from", "wires", "mm", "vias", "pad_hits", "self_hits", "cross_hits", "crossers", "pct_within_1mm_of_designer"]
    print("\t".join(keys))
    for r in rows:
        print("\t".join(str(r.get(k, r.get("not_laid", "")) if k in ("wires", "mm") and "not_laid" in r else r.get(k, "")) for k in keys))


if __name__ == "__main__":
    main()
