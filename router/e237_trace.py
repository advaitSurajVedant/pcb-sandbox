"""E237 (default off): lay P8000's 44 PA connections along the designer's own paths, ALONE (each on the clean input) and in
SEQUENCE (all, in bundle order), with guided.py unchanged; per fail: first blocked spot on the designer path, blocker class, the
designer's real gap. Run with /usr/bin/python3 (pcbnew). usage: e237_trace.py <dir with plain_input + plan/plan.json>"""
import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "router/core"))
sys.path.insert(0, str(ROOT / "router/escape"))
import guided as G  # noqa: E402
import e197_stubs as S  # noqa: E402

OUT = Path(sys.argv[1])
PLAN = json.loads((OUT / "plan/plan.json").read_text())["bundles"]
CLR_SCALE = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
MM = S.MM
DIAG = {}
TAG = "" if CLR_SCALE == 1.0 else f"_clr{CLR_SCALE}"


def first_block(c, bd, accepted):
    """walk the designer's own path (legs, then vias) against the same legality checks guided.py ends with"""
    net = bd["nets"][0]
    nc = c.b.FindNet(net).GetNetCode()
    pad = [p for p in c.pads if p.GetNetCode() == nc][0]
    w = c.width_of(net)
    pts = bd.get("dpts") or []
    for u, v in zip(pts, pts[1:]):
        if (u[0], u[1]) == (v[0], v[1]):
            if not G.via_ok(c, S.v(u[0], u[1]), accepted, nc):
                return dict(at=[u[0], u[1]], what="via", gap=gap_for(c, lambda: G.via_ok(c, S.v(u[0], u[1]), accepted, nc)))
            continue
        ly = G.LAY[u[2]]
        a, b = S.v(u[0], u[1]), S.v(v[0], v[1])
        wn = G.why_not(c, pad, a, b, w, G.PYL[ly], accepted)
        if wn:
            return dict(at=[round(u[0], 2), round(u[1], 2)], what=wn.split(" ")[0], detail=wn, layer=ly,
                        gap=gap_for(c, lambda: not G.why_not(c, pad, a, b, w, G.PYL[ly], accepted)))
    return None


def gap_for(c, ok):
    """the largest clearance (mm) at which the designer's piece still passes: its real gap to that copper"""
    keep = c.clr
    try:
        for k in range(0, 41):
            c.clr = int(keep * (1 - k / 40))
            if ok():
                return round(c.clr / MM, 3)
        return 0.0
    finally:
        c.clr = keep


CAP = {}
_astar = G.astar
_bm = G.build_masks


def _cap(mw, mvia, lane, s, g, slay, glay, nx, ny, b, v, k):
    r = _astar(mw, mvia, lane, s, g, slay, glay, nx, ny, b, v, k)
    CAP["last"] = (mw, nx, ny, s, g, G.H, r[0] is None)
    return r


def _bmc(ob, x0, y0, nx, ny, *a):
    CAP["org"] = (x0, y0)
    return _bm(ob, x0, y0, nx, ny, *a)


G.astar = _cap
WLOG = []
_wn = G.why_not


def _wnl(c, pad, a, b, w, layer, others):
    r = _wn(c, pad, a, b, w, layer, others)
    if r == "wire" and os.environ.get("E238_DIAG"):
        sh = S.seg_shape(a, b, w)
        net = pad.GetNetCode()
        for osh, onet, olay in others:
            if onet != net and olay == layer and sh.Collide(osh, c.clr):
                lo, hi = 0, c.clr
                while hi - lo > 100:
                    m = (lo + hi) // 2
                    lo, hi = (lo, m) if sh.Collide(osh, m) else (m, hi)
                bb = osh.BBox()
                WLOG.append(dict(net=pad.GetNetname(), a=[round(a.x / MM, 2), round(a.y / MM, 2)], b=[round(b.x / MM, 2), round(b.y / MM, 2)],
                                 w=round(w / MM, 3), gap=round(lo / MM, 3), other=onet, obb=[round(bb.GetX() / MM, 2), round(bb.GetY() / MM, 2), round(bb.GetWidth() / MM, 2), round(bb.GetHeight() / MM, 2)]))
                break
    return r


G.why_not = _wnl
G.build_masks = _bmc


def mask_walk(bd):
    """designer path sampled every 0.05 mm against the last search's mask: how much is masked, the first masked spot"""
    mw, nx, ny, s, g, H, failed = CAP["last"]
    x0, y0 = CAP["org"]
    tot = bad = 0
    first = None
    for u, v in zip(bd["dpts"], bd["dpts"][1:]):
        if (u[0], u[1]) == (v[0], v[1]):
            continue
        m = max(int(math.dist(u[:2], v[:2]) / 0.05), 1)
        for q in range(m + 1):
            x, y = u[0] + (v[0] - u[0]) * q / m, u[1] + (v[1] - u[1]) * q / m
            i, j = int(round((x - x0) / H)), int(round((y - y0) / H))
            if 0 <= i < nx and 0 <= j < ny:
                tot += 1
                if mw[u[2]][i * ny + j]:
                    bad += 1
                    if first is None:
                        first = [round(x, 2), round(y, 2), G.LAY[u[2]]]
    return dict(samples=tot, masked=bad, first=first, h=H)


FOOT_HW = float(os.environ.get("E244_HW", "0.1016"))   # half width charged for a keep-out lane
store_bd = []


def make_layfn(mode, store):
    def fn(c, ob, bd, accepted, acc, vias_all, grid, prm):
        bd["dpts"] = bd.get("dpts") or []
        if os.environ.get("E238_PITCH"):
            bd["lane_pitch"] = float(os.environ["E238_PITCH"])
        if CLR_SCALE != 1.0 and CAP.get("scaled") != id(c):
            c.clr = int(c.clr * CLR_SCALE)
            CAP["scaled"] = id(c)
        if mode in ("literal", "literal_alone"):   # E247: planned lanes exactly, no search
            G.DIRECT_ONLY, G.DIRECT = True, True
            store_bd.append(bd["nets"][0])
            if mode == "literal_alone":
                w, v, r = G.lay_bundle(c, ob, bd, [], [], [], grid, prm)
            else:
                w, v, r = G.lay_bundle(c, ob, bd, accepted, acc, vias_all, grid, prm)
            fb = None
        elif mode == "alone":
            w, v, r = G.lay_bundle(c, ob, bd, [], [], [], grid, prm)
            fb = first_block(c, bd, [])
        else:
            acc_k = acc
            if os.environ.get("PCB_E244_FOOT") == "1":   # E244 (default off): unlaid buses' planned footprints are keep-outs
                done = set(store_bd)
                acc_k = list(acc)
                for o in PLAN:
                    if o["nets"][0] in done or o["nets"][0] == bd["nets"][0] or not o.get("dpts") or (o.get("bundle") is not None and o.get("bundle") == bd.get("bundle")):
                        continue
                    for u_, v_ in zip(o["dpts"], o["dpts"][1:]):
                        if (u_[0], u_[1]) != (v_[0], v_[1]):
                            acc_k.append((G.LAY[int(u_[2])], (u_[0], u_[1]), (v_[0], v_[1]), FOOT_HW, o["nets"][0]))
            store_bd.append(bd["nets"][0])
            w, v, r = G.lay_bundle(c, ob, bd, accepted, acc_k, vias_all, grid, prm)
            fb = first_block(c, bd, accepted) if r["laid"] == 0 else None
        store.append(dict(net=bd["nets"][0], bundle=bd.get("bundle"), laid=r["laid"], fails=r["fails"], designer_block=fb,
                          dlen=round(sum(math.dist(a[:2], b[:2]) for a, b in zip(bd.get("dpts") or [], (bd.get("dpts") or [])[1:])), 1),
                          len=r["len_mm"], vias=r["vias"], h_used=r.get("h_used"), wide=r.get("wide"),
                          mask=mask_walk(bd) if (r["laid"] == 0 and "org" in CAP and "last" in CAP) else None))
        return w, v, r
    return fn


res = json.loads((OUT / f"trace{TAG}.json").read_text()) if (OUT / f"trace{TAG}.json").exists() else {}
for mode in (sys.argv[3].split(",") if len(sys.argv) > 3 else ["alone", "sequence"]):
    st = []
    lall = None
    if mode == "twopass":
        def lall(c, ob, bundles, accepted, acc, vias_all, grid, prm, st=st):
            if CLR_SCALE != 1.0:
                c.clr = int(c.clr * CLR_SCALE)
            out = G.lay_two_pass(c, ob, bundles, accepted, acc, vias_all, grid, prm)
            for bd, (w_, v_, r_) in zip(bundles, out):
                st.append(dict(net=bd["nets"][0], bundle=bd.get("bundle"), laid=r_["laid"], fails=r_["fails"], designer_block=None,
                               dlen=0, len=r_["len_mm"], vias=r_["vias"], direct=r_.get("direct"), wide=r_.get("wide"), mask=None))
            return out
    if mode == "litseq":   # E250 step 2: planned buses literally first (pass 1), then guided search for every wire still open (pass 2, original plan for dropped buses)
        ORIG = json.loads((ROOT / os.environ.get("E250_ORIG", "runs/builder/e238x/plan/plan.json")).read_text())["bundles"]

        def lall(c, ob, bundles, accepted, acc, vias_all, grid, prm, st=st):
            G.DIRECT_ONLY, G.DIRECT = True, True
            res = [G.lay_bundle(c, ob, bd, accepted, acc, vias_all, grid, prm) for bd in bundles]
            G.DIRECT_ONLY, G.DIRECT = False, False
            for k, bd in enumerate(bundles):
                if res[k][2]["laid"] == 0:
                    bd2 = dict(ORIG[k]) if bd["plan"] is None else dict(bd)
                    bd2["dpts"] = None
                    res[k] = G.lay_bundle(c, ob, bd2, accepted, acc, vias_all, grid, prm)
                    res[k][2]["pass"] = 2
            for bd, (w_, v_, r_) in zip(bundles, res):
                st.append(dict(net=bd["nets"][0], bundle=bd.get("bundle"), laid=r_["laid"], fails=r_["fails"], designer_block=None,
                               dlen=0, len=r_["len_mm"], vias=r_["vias"], direct=r_.get("direct"), wide=r_.get("wide"), mask=None))
            return res
    G.run(str(OUT / "plain_input.kicad_pcb"), str(OUT / "plan/plan.json"), str(OUT / f"{mode}{TAG}.kicad_pcb"),
          str(OUT / f"{mode}{TAG}_report.json"), True, None, make_layfn(mode, st), lall)
    res[mode] = st
    print(mode, sum(x["laid"] for x in st), "of", len(st), flush=True)
    (OUT / f"trace{TAG}.json").write_text(json.dumps(res, indent=1))

if os.environ.get('E238_DIAG'):
    (OUT / 'wlog.json').write_text(json.dumps(WLOG, indent=0))
