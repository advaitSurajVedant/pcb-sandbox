"""Plan-first core, ribbons (E209 step 4). Run with /usr/bin/python3 (needs pcbnew).
Lays each planned bundle as a ribbon: one wire per connection, side by side on the planned cells and layers at the pin
pitch (at least the board's own width + clearance), corners mitred together, each layer change a row of vias spread to the
via pitch with 45-degree tapers on both sides. A wire that is not legal (clearance to other-net pads, holes, the edge,
earlier wires/vias, by the board's own rules) is left out for Freerouting; nothing illegal is written.
usage: ribbons.py <in.kicad_pcb> <plan.json> <out.kicad_pcb> <report.json> [--lock]
--lock writes the copper as locked (the DSN then carries it as fix: Freerouting cannot move it)."""
import json
import math
import shutil
import sys
from pathlib import Path

import pcbnew

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "escape"))
import e197_stubs as S  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ribpath as RP  # noqa: E402
from ribleg import leg, WHY  # noqa: E402

MM = S.MM
ESC = 1.2  # mm: each ribbon runs straight out of its pin row this far before it turns


def build_poly(plan, ca, cb, grid):
    pts = [ca]
    cs = grid["cell_mm"]
    for st in plan["plan"]["stretches"]:
        for c in st["cells"]:
            pts.append((grid["x0"] + (c[0] + 0.5) * cs, grid["y0"] + (c[1] + 0.5) * cs))
    pts.append(cb)
    return pts


def clean(pts):
    out = []
    for p in pts:
        if out and math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) < 0.05:
            continue
        out.append(p)
    res = [out[0]]
    for i in range(1, len(out) - 1):
        a, b, c = res[-1], out[i], out[i + 1]
        if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) < 1e-6 and \
                (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1]) > 0:
            continue
        res.append(b)
    res.append(out[-1])
    return res


def octi(pts):
    """replace each segment that is not a multiple of 45 degrees by a straight part and a 45-degree part (straight first,
    the last segment diagonal first, so the ribbon leaves and arrives straight out of its pin row)"""
    out = [pts[0]]
    last = len(pts) - 2
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        dx, dy = b[0] - a[0], b[1] - a[1]
        ax, ay = abs(dx), abs(dy)
        if min(ax, ay) < 0.05 or abs(ax - ay) < 0.05:
            out.append(b)
            continue
        sx, sy = (1 if dx > 0 else -1), (1 if dy > 0 else -1)
        if ax > ay:
            st, di = (sx * (ax - ay), 0.0), (sx * ay, sy * ay)
        else:
            st, di = (0.0, sy * (ay - ax)), (sx * ax, sy * ax)
        first = di if k == last else st
        out.append((a[0] + first[0], a[1] + first[1]))
        out.append(b)
    return out


OCTI = True
ASTAR = True
LEGS = True
ACC = []
FIELD = [None]


class Poly:
    def __init__(self, pts):
        self.V = pts
        self.S = [0.0]
        self.d, self.n = [], []
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            self.S.append(self.S[-1] + L)
            d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            self.d.append(d)
            self.n.append((-d[1], d[0]))
        self.len = self.S[-1]
        self.m = [self.n[0]]
        for k in range(1, len(pts) - 1):
            n1, n2 = self.n[k - 1], self.n[k]
            dot = n1[0] * n2[0] + n1[1] * n2[1]
            if dot < -0.5:
                self.m.append(n2)
            else:
                self.m.append(((n1[0] + n2[0]) / (1 + dot), (n1[1] + n2[1]) / (1 + dot)))
        self.m.append(self.n[-1])

    def seg_at(self, s):
        for k in range(len(self.d)):
            if s <= self.S[k + 1] + 1e-9:
                return k
        return len(self.d) - 1

    def pos(self, s, o):
        s = min(max(s, 0.0), self.len)
        for k, sv in enumerate(self.S):
            if abs(s - sv) < 1e-6:
                return (self.V[k][0] + o * self.m[k][0], self.V[k][1] + o * self.m[k][1])
        k = self.seg_at(s)
        t = s - self.S[k]
        return (self.V[k][0] + self.d[k][0] * t + o * self.n[k][0], self.V[k][1] + self.d[k][1] * t + o * self.n[k][1])

    def project(self, x, y):
        best, bs = 1e18, 0.0
        for k in range(len(self.d)):
            t = (x - self.V[k][0]) * self.d[k][0] + (y - self.V[k][1]) * self.d[k][1]
            t = min(max(t, 0.0), self.S[k + 1] - self.S[k])
            px, py = self.V[k][0] + self.d[k][0] * t, self.V[k][1] + self.d[k][1] * t
            dd = math.hypot(px - x, py - y)
            if dd < best:
                best, bs = dd, self.S[k] + t
        return bs

    def lateral(self, x, y):
        """signed distance of a point from the centre line, on the normal of the nearest segment"""
        s = self.project(x, y)
        k = self.seg_at(s)
        p = self.pos(s, 0.0)
        return (x - p[0]) * self.n[k][0] + (y - p[1]) * self.n[k][1]


def lerp_knots(kn, s):
    if s <= kn[0][0]:
        return kn[0][1]
    for (s0, o0), (s1, o1) in zip(kn, kn[1:]):
        if s <= s1:
            return o0 if s1 - s0 < 1e-9 else o0 + (o1 - o0) * (s - s0) / (s1 - s0)
    return kn[-1][1]


def find_pad(c, xy, net):
    best, bd = None, 0.2
    for p in c.pads:
        if p.GetNetname() != net:
            continue
        q = S.mm(p.GetPosition())
        d = math.hypot(q[0] - xy[0], q[1] - xy[1])
        if d < bd:
            best, bd = p, d
    return best


def pad_layer(p):
    if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
        return None
    return "F.Cu" if p.IsOnLayer(pcbnew.F_Cu) else "B.Cu"


LAY = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}


def why_not(c, pad, a, b_, w, layer, others):
    """-> '' if legal else what the stub hits (same tests as e197_stubs.legal_stub)"""
    sh = S.seg_shape(a, b_, w)
    net = pad.GetNetCode()
    for p in c.pads:
        if p.GetNetCode() == net or not p.IsOnLayer(layer):
            continue
        if sh.Collide(c.pad_shape(p, layer), c.clr):
            return "pad " + p.GetParentFootprint().GetReference() + "/" + p.GetNumber()
    for p in c.pads:
        if p.GetNetCode() == net or p.GetDrillSize().x <= 0:
            continue
        if sh.Collide(p.GetEffectiveHoleShape(), c.hole_clr):
            return "hole"
    for e in c.edges:
        if sh.Collide(e, c.edge_clr):
            return "edge"
    for osh, onet, olay in others:
        if onet != net and olay == layer and sh.Collide(osh, c.clr):
            bb = osh.BBox()
            return "wire@%.1f,%.1f" % (bb.GetCenter().x / MM, bb.GetCenter().y / MM)
    return ""


def row_dir(raw, ends):
    """unit vector leaving the pin row (the row's normal, on the side the plan heads to)"""
    c0 = raw[0]
    if len(ends) < 2:
        return (0.0, 1.0)
    sxx = sum((e[0] - c0[0]) ** 2 for e in ends)
    syy = sum((e[1] - c0[1]) ** 2 for e in ends)
    sxy = sum((e[0] - c0[0]) * (e[1] - c0[1]) for e in ends)
    th = 0.5 * math.atan2(2 * sxy, sxx - syy)
    e_ = (-math.sin(th), math.cos(th))
    far = raw[min(3, len(raw) - 1)]
    if (far[0] - c0[0]) * e_[0] + (far[1] - c0[1]) * e_[1] < 0:
        e_ = (-e_[0], -e_[1])
    return e_


def skips(ends, c0, e_):
    """how far the outermost pad centres reach out of the row centre along e_ (+side, -side); 0 for a single row"""
    pr = [(e[0] - c0[0]) * e_[0] + (e[1] - c0[1]) * e_[1] for e in ends]
    return (max(0.0, max(pr)), max(0.0, -min(pr)))


def fan_spread(ends, c0, e_, lp):
    """largest sideways move a wire makes from its pad to its lane (pads sorted sideways, lanes at pitch lp)"""
    q = sorted((e[0] - c0[0]) * (-e_[1]) + (e[1] - c0[1]) * e_[0] for e in ends)
    n = len(q)
    return max(abs(q[k] - (k - (n - 1) / 2) * lp) for k in range(n))


def escape(raw, ends):
    """raw[0] = centre of the pins: put a tip ESC mm straight out of the pin row, drop path points behind the tip"""
    c0 = raw[0]
    if len(ends) < 2 or len(raw) < 3:
        return raw
    sxx = sum((e[0] - c0[0]) ** 2 for e in ends)
    syy = sum((e[1] - c0[1]) ** 2 for e in ends)
    sxy = sum((e[0] - c0[0]) * (e[1] - c0[1]) for e in ends)
    th = 0.5 * math.atan2(2 * sxy, sxx - syy)
    e_ = (-math.sin(th), math.cos(th))
    far = raw[min(3, len(raw) - 1)]
    if (far[0] - c0[0]) * e_[0] + (far[1] - c0[1]) * e_[1] < 0:
        e_ = (-e_[0], -e_[1])
    pitch = max(math.hypot(ends[k + 1][0] - ends[k][0], ends[k + 1][1] - ends[k][1]) for k in range(len(ends) - 1)) if len(ends) > 1 else 0
    reach = ESC   # (tried: ESC + half the ribbon width with cells slid out to it: fewer wires legal, 15 of 87 against 26)
    tip = (c0[0] + e_[0] * reach, c0[1] + e_[1] * reach)
    rest, leading = [], True
    for k, q in enumerate(raw[1:], 1):
        pr = (q[0] - c0[0]) * e_[0] + (q[1] - c0[1]) * e_[1]
        if leading and pr < reach + 0.2 and k < len(raw) - 1:   # a cell centre beside / behind the row: drop it
            continue
        leading = False
        rest.append(q)
    return [c0, tip] + rest


def lay_bundle(c, bd, accepted, grid):
    """-> (wires, vias, report); wires = [(net_code, layer, (x1,y1), (x2,y2), width_iu)], vias = [(net_code, (x,y))]"""
    n = bd["wires"]
    rep = dict(nets=bd["nets"], wires=n, laid=0, vias=0, why="")
    plan = bd
    if bd["plan"] is None:
        rep["why"] = "no plan"
        return [], [], rep
    ea, eb = bd["ends_a"], bd["ends_b"]
    pa = [find_pad(c, ea[i], bd["nets"][i]) for i in range(n)]
    pb = [find_pad(c, eb[i], bd["nets"][i]) for i in range(n)]
    if any(p is None for p in pa + pb):
        rep["why"] = "pad not found"
        return [], [], rep
    ca = (sum(e[0] for e in ea) / n, sum(e[1] for e in ea) / n)
    cb = (sum(e[0] for e in eb) / n, sum(e[1] for e in eb) / n)
    raw = build_poly(bd, ca, cb, grid)
    pts = None
    layers0 = [s["layer"] for s in plan["plan"]["stretches"]]
    if ASTAR and FIELD[0] is not None:
        w0 = max(c.width_of(nm) for nm in bd["nets"]) / MM
        minp0 = w0 + c.clr / MM + 0.02
        pit0 = [x for x in (bd.get("pitch_a"), bd.get("pitch_b")) if x]
        lp0 = min(max(min(pit0) if pit0 else minp0, minp0), 3 * minp0)
        rad = ((n - 1) * lp0 + w0) / 2 + 0.05
        fld = FIELD[0]
        ea_dir = row_dir(raw, ea)
        eb_dir = row_dir(raw[::-1], eb)
        lay0 = layers0[0]
        pl = [pad_layer(p_) for p_ in pa + pb if pad_layer(p_)]
        pref = max(set(pl), key=pl.count) if pl else lay0
        for lay_try in dict.fromkeys([pref, lay0, "F.Cu" if lay0 == "B.Cu" else "B.Cu"]):
            ska, skb = skips(ea, ca, ea_dir), skips(eb, cb, eb_dir)
            ra, rb = ESC + fan_spread(ea, ca, ea_dir, lp0) + 0.5, ESC + fan_spread(eb, cb, eb_dir, lp0) + 0.5
            ptsA = RP.find(fld, lay_try, rad, set(bd["nets"]), ca, ea_dir, cb, eb_dir, c.clr / MM, c.edge_clr / MM, ra, rb, ra + 3.0, rb + 3.0, skip_a=ska, skip_b=skb)
            if ptsA:
                pts = clean(ptsA)
                layers0 = [lay_try]
                plan = dict(bd)
                plan["plan"] = dict(bd["plan"], stretches=[dict(bd["plan"]["stretches"][0], layer=lay_try)], via_rows=[])
                rep["astar"] = lay_try
                break
    if pts is None:
        # leave each pin row at a right angle: first and last leg run outward from the row, not along it
        raw = escape(raw, ea)
        raw = escape(raw[::-1], eb)[::-1]
        pts = clean(octi(clean(raw))) if OCTI else clean(raw)
    if len(pts) < 2:
        rep["why"] = "path too short"
        return [], [], rep
    P = Poly(pts)
    rep["pts"] = [[round(q[0], 2), round(q[1], 2)] for q in pts]
    w = max(c.width_of(nm) for nm in bd["nets"]) / MM
    minp = w + c.clr / MM + 0.02
    pit = [x for x in (bd.get("pitch_a"), bd.get("pitch_b")) if x]
    lp = min(max(min(pit) if pit else minp, minp), 3 * minp)
    vp = c.via_d / MM + c.clr / MM + 0.05
    # lane order: by the pads' sideways position at the start
    qa = [P.lateral(*ea[i]) for i in range(n)]
    qb = [P.lateral(*eb[i]) for i in range(n)]
    order = sorted(range(n), key=lambda i: qa[i])
    rep["order_b"] = "same" if order == sorted(range(n), key=lambda i: qb[i]) else (
        "rev" if order == sorted(range(n), key=lambda i: -qb[i]) else "mixed")
    rank = {i: r for r, i in enumerate(order)}
    off = {i: (rank[i] - (n - 1) / 2) * lp for i in range(n)}
    offv = {i: (rank[i] - (n - 1) / 2) * max(vp, lp) for i in range(n)}
    taper = max(abs(offv[i] - off[i]) for i in range(n)) + 0.25
    eA = (P.S[1] if max(skips(ea, ca, row_dir(raw, ea))) > 0.05 else min(ESC, P.S[1])) if len(ea) >= 2 else 0.0   # straight out of the pin row up to here, wires at the pads' own sideways spots
    eB = (P.len - P.S[-2] if max(skips(eb, cb, row_dir(raw[::-1], eb))) > 0.05 else min(ESC, P.len - P.S[-2])) if len(eb) >= 2 else 0.0
    sA = min(eA + max(abs(qa[i] - off[i]) for i in range(n)) + 0.4, 0.45 * P.len)
    sB = min(eB + max(abs(qb[i] - off[i]) for i in range(n)) + 0.4, 0.45 * P.len)
    # layer events: plan via rows in path order, plus pad-layer changes at the ends
    st = plan["plan"]["stretches"]
    layers = [s["layer"] for s in st]
    ev = []
    for r, (l0, l1) in zip(plan["plan"]["via_rows"], zip(layers, layers[1:])):
        sv = P.project(*r["xy"])
        # keep the row on a straight run, away from corners
        k = P.seg_at(sv)
        lo, hi = P.S[k] + taper + 0.1, P.S[k + 1] - taper - 0.1
        if lo <= hi:
            sv = min(max(sv, lo), hi)
        ev.append([sv, l0, l1, None])
    ev.sort(key=lambda e: e[0])
    wires, vias = [], []
    ok_all = True
    laid = 0
    for i in range(n):
        la, lb = pad_layer(pa[i]), pad_layer(pb[i])
        seq = [(0.0, layers[0])]
        evs = list(ev)
        first = layers[0]
        if la and la != layers[0]:
            evs = [[sA + taper + 0.1, la, layers[0], None]] + evs
            first = la
        last = layers[-1]
        if lb and lb != layers[-1]:
            evs = evs + [[P.len - sB - taper - 0.1, layers[-1], lb, None]]
        kn = [(eA, qa[i]), (sA, off[i])]
        for e in evs:
            s0 = max(e[0] - taper, sA)
            kn += [(s0, off[i]), (e[0], offv[i]), (min(e[0] + taper, P.len - sB), off[i])]
        kn += [(P.len - sB, off[i]), (P.len - eB, qb[i])]
        kn.sort()
        # points of the wire: pad, then knots/vertices in order, then pad
        sset = sorted({round(s, 6) for s, _ in kn} | {round(s, 6) for s in P.S if eA < s < P.len - eB})
        path = [(S.mm(pa[i].GetPosition()), 0.0)]
        for s in sset:
            path.append((P.pos(s, lerp_knots(kn, s)), s))
        path.append((S.mm(pb[i].GetPosition()), P.len))
        net = pa[i].GetNetCode()
        w_iu = c.width_of(bd["nets"][i])
        evq = sorted(evs, key=lambda e: e[0])
        lastl = evq[-1][2] if evq else first
        attempts = [path]
        if LEGS and FIELD[0] is not None:
            attempts.append(None)   # rebuilt below from per-wire end legs
        for att, pth in enumerate(attempts):
            if pth is None:
                mid = [(q_, s_) for q_, s_ in path[1:-1] if sA - 1e-6 <= s_ <= P.len - sB + 1e-6]
                if len(mid) < 1:
                    break
                wmm = w_iu / MM
                clrmm, eclr = c.clr / MM, c.edge_clr / MM
                la_ = leg(FIELD[0], ACC, first, bd["nets"][i], path[0][0], mid[0][0], wmm, clrmm, eclr)
                lb_ = leg(FIELD[0], ACC, lastl, bd["nets"][i], mid[-1][0], path[-1][0], wmm, clrmm, eclr)
                if la_ is None or lb_ is None:
                    rep.setdefault("leg_why", []).append([i, "A" if la_ is None else "B", WHY[0], [round(v, 2) for v in (path[0][0] if la_ is None else mid[-1][0])], [round(v, 2) for v in (mid[0][0] if la_ is None else path[-1][0])]])
                    rep.setdefault("leg_none", 0)
                    rep["leg_none"] += 1
                    break
                pth = [(q_, 0.0) for q_ in la_[:-1]] + mid + [(q_, P.len) for q_ in lb_[1:]]
            cur = first
            legs, vlist = [], []
            qi = 0
            for (p0, s0), (p1, s1) in zip(pth, pth[1:]):
                if p0 != p1:
                    legs.append((cur, p0, p1))
                while qi < len(evq) and abs(s1 - evq[qi][0]) < 1e-5 and s1 > 0:
                    vlist.append(p1)
                    cur = evq[qi][2]
                    qi += 1
            newshapes, good = [], True
            fl = []
            for ly, p0, p1 in legs:
                a_, b_ = S.v(*p0), S.v(*p1)
                wn = why_not(c, pa[i], a_, b_, w_iu, LAY[ly], accepted + newshapes)
                if wn:
                    good = False
                    fl.append(dict(wire=i, why=wn.split(" ")[0].split("@")[0], hit=wn, layer=ly, at=len(newshapes),
                                   leg=[[round(p0[0], 2), round(p0[1], 2)], [round(p1[0], 2), round(p1[1], 2)]], att=att))
                    break
                newshapes.append((S.seg_shape(a_, b_, w_iu), net, LAY[ly]))
            if good:
                for vp_ in vlist:
                    pt = S.v(*vp_)
                    if not S.via_fits(c, pt, c.via_d, accepted + newshapes, net):
                        good = False
                        fl.append(dict(wire=i, why="via", hit="via", at=[round(vp_[0], 2), round(vp_[1], 2)], att=att))
                        break
                    sh = S.seg_shape(pt, pt, int(c.via_d))
                    newshapes += [(sh, net, pcbnew.F_Cu), (sh, net, pcbnew.B_Cu)]
            if good:
                if att:
                    rep["leg_laid"] = rep.get("leg_laid", 0) + 1
                break
            if att == len(attempts) - 1 or pth is None:
                rep.setdefault("fails", []).extend(fl)
            elif att == 0:
                rep.setdefault("fails0", []).extend(fl)
        if not good:
            ok_all = False
            continue
        accepted += newshapes
        for ly, p0, p1 in legs:
            ACC.append((ly, p0, p1, w_iu / MM / 2, bd['nets'][i]))
        for ly, p0, p1 in legs:
            wires.append((net, ly, p0, p1, w_iu))
        for vp_ in vlist:
            vias.append((net, vp_))
        laid += 1
    if laid and FIELD[0] is not None:
        for ly_ in ({rep["astar"]} if rep.get("astar") else set(layers)):
            FIELD[0].laid[ly_].append((pts, ((n - 1) * lp + w) / 2))
    rep["laid"], rep["vias"] = laid, len(vias)
    rep["rows"] = len(ev)
    rep["lane_pitch"] = round(lp, 3)
    if not ok_all:
        rep["why"] = "some wires illegal"
    return wires, vias, rep


def main():
    a = sys.argv[1:]
    lock = "--lock" in a
    a = [x for x in a if x != "--lock"]
    src, planf, dst, repf = Path(a[0]), Path(a[1]), Path(a[2]), Path(a[3])
    plan = json.loads(Path(planf).read_text())
    c = S.Ctx(src)
    FIELD[0] = RP.Field(c, MM) if ASTAR else None
    accepted = []
    allw, allv, reps = [], [], []
    for bd in plan["bundles"]:
        w, v, r = lay_bundle(c, bd, accepted, plan["grid"])
        allw += w
        allv += v
        reps.append(r)
    for net, ly, p0, p1, w in allw:
        t = pcbnew.PCB_TRACK(c.b)
        t.SetStart(S.v(*p0))
        t.SetEnd(S.v(*p1))
        t.SetWidth(w)
        t.SetLayer(LAY[ly])
        t.SetNetCode(net)
        if lock:
            t.SetLocked(True)
        c.b.Add(t)
    nc = c.b.GetDesignSettings().m_NetSettings.GetDefaultNetclass()
    for net, p in allv:
        vv = pcbnew.PCB_VIA(c.b)
        vv.SetPosition(S.v(*p))
        vv.SetWidth(c.via_d)
        vv.SetDrill(nc.GetViaDrill())
        vv.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        vv.SetNetCode(net)
        if lock:
            vv.SetLocked(True)
        c.b.Add(vv)
    dst.parent.mkdir(parents=True, exist_ok=True)
    pcbnew.SaveBoard(str(dst), c.b)
    for ext in (".kicad_pro", ".kicad_dru"):
        if src.with_suffix(ext).exists() and src.with_suffix(ext).resolve() != dst.with_suffix(ext).resolve():
            shutil.copyfile(src.with_suffix(ext), dst.with_suffix(ext))
    tot = sum(r["wires"] for r in reps)
    laid = sum(r["laid"] for r in reps)
    summ = dict(bundles=len(reps), wires_planned=tot, wires_laid=laid, share=round(laid / max(tot, 1), 3),
                copper_segments=len(allw), vias=len(allv), locked=lock)
    repf.write_text(json.dumps(dict(summary=summ, bundles=reps), indent=1))
    print(json.dumps(summ))


if __name__ == "__main__":
    main()
