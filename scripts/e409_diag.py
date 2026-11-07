"""E409 s2: per unlaid connection: lays alone? designer path vs search box, vs kept copper; whole-board box; failure type.
usage: /usr/bin/python3 scripts/e409_diag.py -> runs/builder/e409/s2.json"""
import json, sys, re, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "scripts/e409_ownlay.py").read_text()
head = src.split("r = A.autopsy(str(START)")[0]


def setup(wi):
    g = {"__name__": "x", "__file__": str(ROOT / "scripts/e409_ownlay.py")}
    sys.argv = ["x", str(wi)]
    exec(head, g)
    return g


def sd(p, q, r, s):
    def pt(a, b, c):
        dx, dy = c[0] - b[0], c[1] - b[1]
        L = dx * dx + dy * dy
        t = 0 if L == 0 else max(0, min(1, ((a[0] - b[0]) * dx + (a[1] - b[1]) * dy) / L))
        return math.hypot(a[0] - b[0] - t * dx, a[1] - b[1] - t * dy)

    def f(o, x, y):
        return (x[0] - o[0]) * (y[1] - o[1]) - (x[1] - o[1]) * (y[0] - o[0])
    if f(p, q, r) * f(p, q, s) < 0 and f(r, s, p) * f(r, s, q) < 0:
        return 0
    return min(pt(p, r, s), pt(q, r, s), pt(r, p, q), pt(s, p, q))


def copper(pcbnew, b, net_ok):
    segs, vias = [], []
    mm = pcbnew.ToMM
    for t in b.GetTracks():
        nm = t.GetNetname()
        if not net_ok(nm):
            continue
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            vias.append((nm, mm(p.x), mm(p.y), mm(t.GetWidth()) / 2))
        else:
            a, e = t.GetStart(), t.GetEnd()
            segs.append((nm, t.GetLayer(), (mm(a.x), mm(a.y)), (mm(e.x), mm(e.y)), mm(t.GetWidth()) / 2))
    return segs, vias


out = []
for wi in (0, 1, 2):
    g = setup(wi)
    pcbnew = g["pcbnew"]; MF = g["MF"]; F = g["F"]
    A, START, inp, lifted, bk, BOXv = g["A"], g["START"], g["inp"], g["lifted"], g["bk"], g["BOX"]
    prev = json.load(open(ROOT / ("runs/builder/e409/w%d.json" % wi)))
    unl = {r["net"] for r in prev["rows"] if not r.get("kept")}
    r0 = A.autopsy(str(START), str(inp))
    todo = [o for o in r0["list"] if o["net"] in unl]
    ib = pcbnew.LoadBoard(str(ROOT / "runs/fixtures/nunchuk_rf_hw_NunchukRF_V3/raw.kicad_pcb")); lb = pcbnew.LoadBoard(str(lifted))
    bbx = ib.GetBoardEdgesBoundingBox()
    full = [pcbnew.ToMM(bbx.GetLeft()), pcbnew.ToMM(bbx.GetTop()), pcbnew.ToMM(bbx.GetRight()), pcbnew.ToMM(bbx.GetBottom())]
    lifted_nets = {o["net"] for o in r0["list"]}
    ks, kv = copper(pcbnew, lb, lambda n: n not in lifted_nets and n != "")
    Fn = g["BoxFinisher"](str(START), str(inp))
    txt = START.read_text()
    ids = {nm: int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "([^"]*)"\)', txt, re.M)}

    def trylay(o, box):
        g["BOX"][:] = box
        try:
            res = Fn.lay(o)
        except Exception as e:  # noqa: BLE001
            return "err " + str(e)[:40]
        if not res:
            return "no path"
        ls, _ = MF.lines_for(Fn, ids, o["net"], res)
        cur = ROOT / "runs/builder/e409/diag_cur.kicad_pcb"
        MF.write(START, cur, [ls]); F._sidecars(lifted, cur); F.refill(cur)
        nd = F.vdelta(F.vkeys(F.drc(cur)), bk)
        nd.pop("track_dangling|Track", None)
        return "laid" if not nd else "found, DRC " + ",".join("%s x%d" % (k, v) for k, v in nd.items())
    for o in todo:
        net = o["net"]
        box = list(BOXv)
        xs = [box[0], box[2], o["a"][0] - 1, o["a"][0] + 1, o["b"][0] - 1, o["b"][0] + 1]
        ys = [box[1], box[3], o["a"][1] - 1, o["a"][1] + 1, o["b"][1] - 1, o["b"][1] + 1]
        rect = [min(xs), min(ys), max(xs), max(ys)]
        ds, dv = copper(pcbnew, ib, lambda n, net=net: n == net)
        px = [o["a"][0], o["b"][0]]; py = [o["a"][1], o["b"][1]]
        loc = [min(px) - 3, min(py) - 3, max(px) + 3, max(py) + 3]
        inl = lambda x, y: loc[0] <= x <= loc[2] and loc[1] <= y <= loc[3]
        ds2 = [s for s in ds if inl(*s[2]) or inl(*s[3])]
        dv2 = [v for v in dv if inl(v[1], v[2])]
        pts = [p for s in ds2 for p in (s[2], s[3])] + [(v[1], v[2]) for v in dv2]
        if pts:
            ext = [min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)]
            outside = sum(1 for p in pts if not (rect[0] <= p[0] <= rect[2] and rect[1] <= p[1] <= rect[3]))
        else:
            ext, outside = None, 0
        clr = 0.2
        hits = {}

        def hit(n):
            hits[n] = hits.get(n, 0) + 1
        for s in ds2:
            for k in ks:
                if k[1] == s[1] and sd(s[2], s[3], k[2], k[3]) < s[4] + k[4] + clr:
                    hit(k[0])
            for v in kv:
                if sd(s[2], s[3], (v[1], v[2]), (v[1], v[2])) < s[4] + v[3] + clr:
                    hit(v[0])
        for v in dv2:
            for k in ks:
                if sd((v[1], v[2]), (v[1], v[2]), k[2], k[3]) < v[3] + k[4] + clr:
                    hit(k[0])
            for w in kv:
                if math.hypot(v[1] - w[1], v[2] - w[2]) < v[3] + w[3] + clr:
                    hit(w[0])
        a = trylay(o, BOXv); w = trylay(o, full)
        out.append({"sq": wi, "net": net, "class": o["class"], "mm": round(o["length"], 1), "alone": a, "rect": [round(x, 1) for x in rect],
                    "designer_ext": [round(x, 1) for x in ext] if ext else None, "pieces_outside": outside, "pieces": len(pts), "hits": hits, "whole_board": w})
        print(json.dumps(out[-1])[:300], flush=True)
json.dump(out, open(ROOT / "runs/builder/e409/s2.json", "w"), indent=1)
