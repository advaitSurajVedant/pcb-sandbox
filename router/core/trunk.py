"""Plan-first core, ribbon trunk + wire-by-wire ends (E214). Run with /usr/bin/python3 (pcbnew + scipy). Default off.
Per bundle: the plan path is cut where it is at least d mm (2 x pin pitch) from both pin rows; the middle of the path is laid
as one rigid ribbon (each wire at a fixed lateral slot, pitch = width + clearance, order from the pins, layer changes as a
group through a row of vias with the slots spread to the via pitch); each wire's two ends are laid alone by guided.py's
two-layer A* from the pin to the wire's slot at the trunk mouth (cost length + bend + via, no lane term). A wire whose trunk or
either end does not fit is dropped whole (its trunk is taken out again); a bundle too short for a trunk falls back to
guided.py's wire-by-wire lay_bundle. Outer wires are ended first so the inner ones keep their straight way out of the mouth.
usage: trunk.py <in.kicad_pcb> <plan.json> <out.kicad_pcb> <report.json> [--lock] [--d MM] [--b B] [--v V]"""
import math
import sys
from pathlib import Path

import numpy as np
import pcbnew

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guided as G  # noqa: E402
import ribbons as R  # noqa: E402
import ribpath as RP  # noqa: E402
import e197_stubs as S  # noqa: E402
import keepcalls as KC  # noqa: E402

MM = S.MM
LAY, PYL = G.LAY, G.PYL
FIELD = [None]


def end_leg(c, ob, pad, mouth, mlay, w_iu, accepted, acc, vias_all, prm):
    """pad -> mouth point on layer mlay (name). -> (legs [(layer, a, b)], vias [pt], why)"""
    net = pad.GetNetCode()
    wmm = w_iu / MM
    clr, eclr, via_d = c.clr / MM, c.edge_clr / MM, c.via_d / MM
    p0 = S.mm(pad.GetPosition())
    fb = pad.GetParentFootprint().GetBoundingBox(False, False)
    allp = [p0, mouth, (fb.GetX() / MM, fb.GetY() / MM), (fb.GetRight() / MM, fb.GetBottom() / MM)]
    x0 = min(q[0] for q in allp) - G.MARGIN
    y0 = min(q[1] for q in allp) - G.MARGIN
    for hh in (0.05, 0.1, 0.15, 0.2):
        G.set_h(hh)
        nx = int((max(q[0] for q in allp) + G.MARGIN - x0) / G.H) + 2
        ny = int((max(q[1] for q in allp) + G.MARGIN - y0) / G.H) + 2
        if nx * ny <= G.MAXCELLS:
            break
    if nx * ny > G.MAXCELLS:
        return None, None, "big"
    H = G.H
    sl = R.pad_layer(pad)
    ml = LAY.index(mlay)
    why = "?"
    for tight in (0.02, 0.0):
        mw, mvia = G.build_masks(ob, x0, y0, nx, ny, pad.GetNetname(), wmm, via_d, clr - tight, eclr, acc, vias_all)
        st = G.find_stub(c, pad, p0, [LAY.index(sl)] if sl else [0, 1], mw, x0, y0, nx, ny, w_iu, accepted)
        if st is None:
            why = "no stub"
            continue
        t0, l0 = st
        s = (int(round((t0[0] - x0) / H)), int(round((t0[1] - y0) / H)))
        g = (int(round((mouth[0] - x0) / H)), int(round((mouth[1] - y0) / H)))
        if not (0 <= g[0] < nx and 0 <= g[1] < ny):
            return None, None, "mouth outside"
        for li in (0, 1):
            for cc in (s, g):
                mw[li][cc[0], cc[1]] = False
        mwb = [bytes(mw[0].ravel()), bytes(mw[1].ravel())]
        path, why = G.astar(mwb, bytes(mvia.ravel()), np.zeros(nx * ny, np.float32), s, g, [l0], [ml], nx, ny, prm["b"], prm["v"], 0.0)
        if path is None:
            continue
        runs, vlist = G.to_runs(path, x0, y0)
        tried = "illegal"
        for mode in ("los", "raw"):
            legs, ok, new = [], True, []
            for (ly, pts, cells) in runs:
                cl = cells
                if mode == "los":
                    cl = G.simplify(cells, mwb[LAY.index(ly)], ny)
                cl = G.merge_collinear(cl) if len(cl) > 2 else cl
                pp = [(x0 + q[1] * H, y0 + q[2] * H) for q in cl]
                if cells is runs[0][2]:
                    pp = ([p0] if t0 != p0 else []) + [t0] + pp[1:]
                if cells is runs[-1][2]:
                    pp = pp[:-1] + [mouth]
                for a_, b_ in zip(pp, pp[1:]):
                    if a_ != b_:
                        legs.append((ly, a_, b_))
            for ly, a_, b_ in legs:
                if G.why_not(c, pad, S.v(*a_), S.v(*b_), w_iu, PYL[ly], accepted + new):
                    ok = False
                    break
                new.append((S.seg_shape(S.v(*a_), S.v(*b_), w_iu), net, PYL[ly]))
            if ok:
                for vp in vlist:
                    if not G.via_ok(c, S.v(*vp), accepted + new, net):
                        ok = False
                        break
                    sh = S.seg_shape(S.v(*vp), S.v(*vp), int(c.via_d))
                    new += [(sh, net, pcbnew.F_Cu), (sh, net, pcbnew.B_Cu)]
            if ok:
                return legs, vlist, ""
        why = tried
    return None, None, why


_TL = {}


def _forced_layer(bd, prm):
    """E215 (default off): --tl 1 = the designer's layer for this bundle's middle; --tl 2 = per board, the layer whose
    designer copper runs in the trunk's direction. Reads the json of scripts/e215_oracle.py named by $E215_ORACLE."""
    mode = int(prm.get("tl", 0))
    if not mode:
        return None
    if "j" not in _TL:
        import json, os
        _TL["j"] = json.load(open(os.environ["E215_ORACLE"]))
    j = _TL["j"]
    if mode == 2:
        # trunk direction from the pin-row centres
        ea, eb = bd["ends_a"], bd["ends_b"]
        dx = sum(e[0] for e in eb) / len(eb) - sum(e[0] for e in ea) / len(ea)
        dy = sum(e[1] for e in eb) / len(eb) - sum(e[1] for e in ea) / len(ea)
        return j["dir"]["H" if abs(dx) > abs(dy) else "V"]
    for r in j["bundles"]:
        if r["nets"] == bd["nets"] and r["share"]:
            return max(r["share"], key=r["share"].get)
    return None


def lay_bundle(c, ob, bd, accepted, acc, vias_all, grid, prm):
    if bd.get("noastar") and prm.get("astar", 1):   # E219 (plan json flag only): lay this bundle from the plan's own rows
        prm = dict(prm, astar=0)
    arm =int(prm.get("arm", 0))
    if arm and bd["plan"] is not None and not bd.get("_armed"):
        # E212 step 3 (default off): keep call per wire, layer-change call per bundle
        n0 = bd["wires"]
        pa0 = [R.find_pad(c, bd["ends_a"][i], bd["nets"][i]) for i in range(n0)]
        pb0 = [R.find_pad(c, bd["ends_b"][i], bd["nets"][i]) for i in range(n0)]
        if not any(p is None for p in pa0 + pb0):
            lc = {}
            for s_ in bd["plan"]["stretches"]:
                lc[s_["layer"]] = lc.get(s_["layer"], 0) + len(s_["cells"])
            dom = max(lc, key=lc.get)
            keep, chg = KC.calls(arm, KC.feats(c, bd, [R.pad_layer(p) for p in pa0], [R.pad_layer(p) for p in pb0], dom, MM))
            ks = [i for i in range(n0) if keep[i]]
            bd2 = dict(bd, _armed=1, wires=len(ks), nets=[bd["nets"][i] for i in ks], ends_a=[bd["ends_a"][i] for i in ks],
                       ends_b=[bd["ends_b"][i] for i in ks])
            p2 = dict(prm, astar=0 if (chg and bd["plan"]["via_rows"]) else prm.get("astar", 1))
            if not ks:
                return [], [], dict(nets=bd["nets"], wires=n0, laid=0, vias=0, len_mm=0.0, trunk_mm=0.0, ends_mm=0.0, fails=[],
                                    why="model: all alone", kept=0, change=chg)
            w_, v_, r_ = lay_bundle(c, ob, bd2, accepted, acc, vias_all, grid, p2)
            r_["wires"], r_["nets"], r_["kept"], r_["change"] = n0, bd["nets"], len(ks), chg
            return w_, v_, r_
    n = bd["wires"]
    rep = dict(nets=bd["nets"], wires=n, laid=0, vias=0, len_mm=0.0, trunk_mm=0.0, ends_mm=0.0, fails=[])
    if bd["plan"] is None:
        rep["why"] = "no plan"
        return [], [], rep
    ea, eb = bd["ends_a"], bd["ends_b"]
    pa = [R.find_pad(c, ea[i], bd["nets"][i]) for i in range(n)]
    pb = [R.find_pad(c, eb[i], bd["nets"][i]) for i in range(n)]
    if any(p is None for p in pa + pb):
        rep["why"] = "pad not found"
        return [], [], rep
    ca = (sum(e[0] for e in ea) / n, sum(e[1] for e in ea) / n)
    cb = (sum(e[0] for e in eb) / n, sum(e[1] for e in eb) / n)
    raw = R.build_poly(bd, ca, cb, grid)
    plan_pts = R.clean(raw)
    layers0 = [s_["layer"] for s_ in bd["plan"]["stretches"]]
    via_rows = bd["plan"]["via_rows"]
    if prm.get("astar", 1):
        if FIELD[0] is None:
            FIELD[0] = RP.Field(c, MM)
        w0 = max(c.width_of(nm) for nm in bd["nets"]) / MM
        minp0 = w0 + c.clr / MM + 0.02
        pit0 = [x for x in (bd.get("pitch_a"), bd.get("pitch_b")) if x]
        lp0 = min(max(min(pit0) if pit0 else minp0, minp0), 3 * minp0)
        rad = ((n - 1) * lp0 + w0) / 2 + 0.05
        ea_dir, eb_dir = R.row_dir(raw, ea), R.row_dir(raw[::-1], eb)
        pl = [R.pad_layer(p_) for p_ in pa + pb if R.pad_layer(p_)]
        pref = max(set(pl), key=pl.count) if pl else layers0[0]
        forced = _forced_layer(bd, prm)
        for lay_try in dict.fromkeys(([forced] if forced else []) + [pref, layers0[0], "F.Cu" if layers0[0] == "B.Cu" else "B.Cu"]):
            ska, skb = R.skips(ea, ca, ea_dir), R.skips(eb, cb, eb_dir)
            ra, rb = R.ESC + R.fan_spread(ea, ca, ea_dir, lp0) + 0.5, R.ESC + R.fan_spread(eb, cb, eb_dir, lp0) + 0.5
            ptsA = RP.find(FIELD[0], lay_try, rad, set(bd["nets"]), ca, ea_dir, cb, eb_dir, c.clr / MM, c.edge_clr / MM, ra, rb,
                           ra + 3.0, rb + 3.0, skip_a=ska, skip_b=skb,
                           corr=(RP.corridor_mask(FIELD[0], bd["corridor"][lay_try], bd["corridor"]["r_mm"]) if bd.get("corridor") and bd["corridor"].get(lay_try) else None))
            if ptsA:
                plan_pts = R.clean(ptsA)
                layers0, via_rows = [lay_try], []
                rep["astar"] = lay_try
                rep["field_key"] = (lay_try, plan_pts, rad)
                break
    if prm.get("r") and prm.get("astar", 1) and "astar" not in rep and n > 1 and prm.get("_defer") is None:
        # try both (rolling the lists back in between): the narrowed ribbons, or today's polyline; keep the one that lays more
        def snap():
            return accepted[:], acc[:], vias_all[:], {k_: list(v_) for k_, v_ in FIELD[0].laid.items()}

        def back(sn):
            accepted[:], acc[:], vias_all[:] = sn[0][:], sn[1][:], sn[2][:]
            FIELD[0].laid = {k_: list(v_) for k_, v_ in sn[3].items()}
        s0 = snap()
        resn = narrow(c, ob, bd, plan_pts, accepted, acc, vias_all, grid, prm)
        sn = snap()
        back(s0)
        resb = lay_bundle(c, ob, bd, accepted, acc, vias_all, grid, dict(prm, r=0))
        if resn[2]["laid"] >= resb[2]["laid"]:
            back(sn)
            return resn
        resb[2]["narrow_lost"] = resn[2]["laid"]
        return resb
    if (prm.get("c1") or prm.get("r")) and prm.get("astar", 1) and "astar" not in rep and len(plan_pts) >= 2:
        rep["why"] = "no ribbon path"
        rep["lost"] = list(range(n))
        return [], [], rep
    if len(plan_pts) < 2:
        rep["why"] = "path too short"
        return [], [], rep
    P = R.Poly(plan_pts)
    w = max(c.width_of(nm) for nm in bd["nets"]) / MM
    minp = w + c.clr / MM + 0.02
    pit = [x for x in (bd.get("pitch_a"), bd.get("pitch_b")) if x]
    lp = min(max(min(pit) if pit else minp, minp), 3 * minp)
    vp = c.via_d / MM + c.clr / MM + 0.05
    spread = (n - 1) * max(vp, lp) / 2
    fct = prm.get("_f", 2)
    da = prm.get("d", 0) or fct * (bd.get("pitch_a") or 1.27)
    db = prm.get("d", 0) or fct * (bd.get("pitch_b") or 1.27)
    pta = [S.mm(p.GetPosition()) for p in pa]
    ptb = [S.mm(p.GetPosition()) for p in pb]

    def clear(s, pts, d):
        q = P.pos(s, 0.0)
        return min(math.hypot(q[0] - x, q[1] - y) for x, y in pts) >= d + spread

    sa = 0.0
    while sa < P.len and not clear(sa, pta, da):
        sa += 0.1
    sb = P.len
    while sb > 0 and not clear(sb, ptb, db):
        sb -= 0.1
    taper = spread * 0.0 + (max(vp, lp) - lp) * (n - 1) / 2 + 0.25
    st = bd["plan"]["stretches"]
    layers = layers0
    ev = []
    for r, (l0, l1) in zip(via_rows, zip(layers, layers[1:])):
        sv = P.project(*r["xy"])
        k = P.seg_at(sv)
        lo, hi = P.S[k] + taper + 0.1, P.S[k + 1] - taper - 0.1
        if lo <= hi:
            sv = min(max(sv, lo), hi)
        ev.append([sv, l0, l1])
    ev.sort(key=lambda e: e[0])
    layer_a = layers[min(sum(1 for e in ev if e[0] < sa), len(layers) - 1)]
    inside = [e for e in ev if sa <= e[0] <= sb]
    layer_b = layers[min(sum(1 for e in ev if e[0] <= sb), len(layers) - 1)]
    if sb - sa < 1.0 + 2 * taper * len(inside):
        if prm.get("d1") and fct > 1:   # E214 B3: retry a short bundle with the trunk starting 1 pitch from the pins
            return lay_bundle(c, ob, bd, accepted, acc, vias_all, grid, dict(prm, _f=1))
        rep2 = None
        w_, v_, rep2 = G.lay_bundle(c, ob, bd, accepted, acc, vias_all, grid, dict(prm, k=prm.get('fk', 0.5)))
        rep2["fallback"] = "short trunk %.1f mm" % max(sb - sa, 0.0)
        rep2["trunk_mm"], rep2["ends_mm"] = 0.0, rep2["len_mm"]
        return w_, v_, rep2
    qa = [P.lateral(*ea[i]) for i in range(n)]
    order = sorted(range(n), key=lambda i: qa[i])
    rank = {i: r for r, i in enumerate(order)}
    off = {i: (rank[i] - (n - 1) / 2) * lp for i in range(n)}
    offv = {i: (rank[i] - (n - 1) / 2) * max(vp, lp) for i in range(n)}
    rep.update(trunk=[round(sa, 1), round(sb, 1), round(P.len, 1)], rows=len(inside), lane_pitch=round(lp, 3),
               layers=[layer_a, layer_b])
    # ---- trunks: try the whole ribbon at a few sideways shifts, keep the shift that fits most wires
    def try_trunks(sh):
        out, fails, taken = {}, [], []
        for i in range(n):
            o1, o2 = off[i] + sh, offv[i] + sh
            kn = [(sa, o1)]
            for e in inside:
                kn += [(max(e[0] - taper, sa), o1), (e[0], o2), (min(e[0] + taper, sb), o1)]
            kn.append((sb, o1))
            kn.sort()
            sset = sorted({round(s, 6) for s, _ in kn} | {round(s, 6) for s in P.S if sa < s < sb})
            pts = [(P.pos(s, R.lerp_knots(kn, s)), s) for s in sset]
            w_iu = c.width_of(bd["nets"][i])
            net = pa[i].GetNetCode()
            cur = layer_a
            legs, vlist, qi = [], [], 0
            for (p0, s0), (p1, s1) in zip(pts, pts[1:]):
                if p0 != p1:
                    legs.append((cur, p0, p1))
                while qi < len(inside) and abs(s1 - inside[qi][0]) < 1e-5:
                    vlist.append(p1)
                    cur = inside[qi][2]
                    qi += 1
            new, good, wn = [], True, ""
            for ly, a_, b_ in legs:
                wn = G.why_not(c, pa[i], S.v(*a_), S.v(*b_), w_iu, PYL[ly], accepted + taken + new)
                if wn:
                    good = False
                    break
                new.append((S.seg_shape(S.v(*a_), S.v(*b_), w_iu), net, PYL[ly]))
            if good:
                for vpt in vlist:
                    if not G.via_ok(c, S.v(*vpt), accepted + taken + new, net):
                        good, wn = False, "via"
                        break
                    shp = S.seg_shape(S.v(*vpt), S.v(*vpt), int(c.via_d))
                    new += [(shp, net, pcbnew.F_Cu), (shp, net, pcbnew.B_Cu)]
            if not good:
                fails.append([i, "trunk", wn.split(" ")[0], wn, [round(q, 1) for q in (legs[len(new)][1] if len(new) < len(legs) else (0, 0))]] + ([G.NET2B.get(G.LAST_NET)] if wn == "wire" else []))
                continue
            taken += new
            out[i] = dict(legs=legs, vias=vlist, shapes=new, w=w_iu, ma=P.pos(sa, off[i] + sh), mb=P.pos(sb, off[i] + sh))
        return out, fails

    best = None
    step = prm.get("shift", 0.4)
    for sh in [0.0] + [sg * step * k for k in range(1, 9) for sg in (1, -1)]:
        out, fails = try_trunks(sh)
        if best is None or len(out) > len(best[1]):
            best = (sh, out, fails)
        if len(out) == n:
            break
    sh, trunk, tf = best
    rep["fails"] += tf
    rep["shift"] = round(sh, 2)
    for i, t in trunk.items():
        t["acc"] = [(ly, a_, b_, t["w"] / MM / 2, bd["nets"][i]) for ly, a_, b_ in t["legs"]]
        t["vs"] = [(q, bd["nets"][i]) for q in t["vias"]]
        accepted += t["shapes"]
        acc += t["acc"]
        vias_all += t["vs"]

    def drop(i):
        t = trunk.pop(i)
        dead = {id(x) for x in t["shapes"]}
        accepted[:] = [x for x in accepted if id(x) not in dead]
        da_ = {id(x) for x in t["acc"]}
        acc[:] = [x for x in acc if id(x) not in da_]
        dv = {id(x) for x in t["vs"]}
        vias_all[:] = [x for x in vias_all if id(x) not in dv]

    def finish():
        nonlocal accepted, acc, vias_all
        # ---- ends, outer slots first
        wires, vias = [], []
        for i in sorted(trunk, key=lambda j: (1 if prm.get('inner') else -1) * abs(off[j])):
            t = trunk[i]
            w_iu, net = t["w"], pa[i].GetNetCode()
            la, va, wa = end_leg(c, ob, pa[i], t["ma"], layer_a, w_iu, accepted, acc, vias_all, prm)
            if la is None:
                rep["fails"].append([i, "end", "A", wa])
                drop(i)
                continue
            # A's copper joins the lists so B's search sees it
            ashapes = [(S.seg_shape(S.v(*a_), S.v(*b_), w_iu), net, PYL[ly]) for ly, a_, b_ in la]
            for vpt in va:
                sh = S.seg_shape(S.v(*vpt), S.v(*vpt), int(c.via_d))
                ashapes += [(sh, net, pcbnew.F_Cu), (sh, net, pcbnew.B_Cu)]
            aacc = [(ly, a_, b_, w_iu / MM / 2, bd["nets"][i]) for ly, a_, b_ in la]
            avs = [(q, bd["nets"][i]) for q in va]
            accepted += ashapes
            acc += aacc
            vias_all += avs
            lb, vb, wb = end_leg(c, ob, pb[i], t["mb"], layer_b, w_iu, accepted, acc, vias_all, prm)
            if lb is None:
                rep["fails"].append([i, "end", "B", wb])
                da2 = {id(x) for x in ashapes}
                accepted[:] = [x for x in accepted if id(x) not in da2]
                acc[:] = [x for x in acc if id(x) not in {id(y) for y in aacc}]
                vias_all[:] = [x for x in vias_all if id(x) not in {id(y) for y in avs}]
                drop(i)
                continue
            lb = [(ly, b_, a_) for ly, a_, b_ in reversed(lb)]
            for ly, a_, b_ in lb:
                accepted.append((S.seg_shape(S.v(*a_), S.v(*b_), w_iu), net, PYL[ly]))
                acc.append((ly, a_, b_, w_iu / MM / 2, bd["nets"][i]))
            for vpt in vb:
                sh = S.seg_shape(S.v(*vpt), S.v(*vpt), int(c.via_d))
                accepted += [(sh, net, pcbnew.F_Cu), (sh, net, pcbnew.B_Cu)]
                vias_all.append((vpt, bd["nets"][i]))
            for ly, a_, b_ in la + t["legs"] + lb:
                wires.append((net, ly, a_, b_, w_iu))
            for vpt in va + t["vias"] + vb:
                vias.append((net, vpt))
            ln = lambda L: sum(math.hypot(b_[0] - a_[0], b_[1] - a_[1]) for _, a_, b_ in L)  # noqa: E731
            rep.setdefault("enddet", []).append([i, round(ln(la), 1), round(math.dist(S.mm(pa[i].GetPosition()), t["ma"]), 1), len(va),
                                                 round(ln(lb), 1), round(math.dist(S.mm(pb[i].GetPosition()), t["mb"]), 1), len(vb)])
            rep["trunk_mm"] += ln(t["legs"])
            rep["ends_mm"] += ln(la) + ln(lb)
            rep["laid"] += 1
        fk = rep.pop("field_key", None)
        if fk and rep["laid"]:
            FIELD[0].laid[fk[0]].append((fk[1], fk[2]))
        rep["lost"] = sorted({f[0] for f in rep["fails"] if f[1] in ("trunk", "end")})
        rep["vias"] = len(vias)
        rep["len_mm"] = round(rep["trunk_mm"] + rep["ends_mm"], 1)
        rep["trunk_mm"], rep["ends_mm"] = round(rep["trunk_mm"], 1), round(rep["ends_mm"], 1)
        return wires, vias, rep

    if prm.get("_defer") is not None:
        return DEFER, finish, rep
    return finish()


DEFER = object()


def narrow(c, ob, bd, plan_pts, accepted, acc, vias_all, grid, prm):
    """E218 arm R: no pad-free path for the whole ribbon: lay the widest run of neighbouring wires that has one (a narrower
    ribbon), then the wires on each side the same way. Wires with no path at all are lost (left to the wire-by-wire stage)."""
    n = bd["wires"]
    P0 = R.Poly(plan_pts)
    order = sorted(range(n), key=lambda i: P0.lateral(*bd["ends_a"][i]))
    w0 = max(c.width_of(nm) for nm in bd["nets"]) / MM
    minp0 = w0 + c.clr / MM + 0.02
    pit0 = [x for x in (bd.get("pitch_a"), bd.get("pitch_b")) if x]
    lp0 = min(max(min(pit0) if pit0 else minp0, minp0), 3 * minp0)
    if FIELD[0] is None:
        FIELD[0] = RP.Field(c, MM)
    ea, eb = bd["ends_a"], bd["ends_b"]
    ca = (sum(e[0] for e in ea) / n, sum(e[1] for e in ea) / n)
    cb = (sum(e[0] for e in eb) / n, sum(e[1] for e in eb) / n)
    raw = R.build_poly(bd, ca, cb, grid)
    ea_dir, eb_dir = R.row_dir(raw, ea), R.row_dir(raw[::-1], eb)
    lays = dict.fromkeys([bd["plan"]["stretches"][0]["layer"], "F.Cu", "B.Cu"])

    def fits(idx):
        k = len(idx)
        ea_, eb_ = [ea[i] for i in idx], [eb[i] for i in idx]
        ca_ = (sum(e[0] for e in ea_) / k, sum(e[1] for e in ea_) / k)
        cb_ = (sum(e[0] for e in eb_) / k, sum(e[1] for e in eb_) / k)
        rad = ((k - 1) * lp0 + w0) / 2 + 0.05
        ska, skb = R.skips(ea_, ca_, ea_dir), R.skips(eb_, cb_, eb_dir)
        ra, rb = R.ESC + R.fan_spread(ea_, ca_, ea_dir, lp0) + 0.5, R.ESC + R.fan_spread(eb_, cb_, eb_dir, lp0) + 0.5
        for lay_try in lays:
            if RP.find(FIELD[0], lay_try, rad, set(bd["nets"][i] for i in idx), ca_, ea_dir, cb_, eb_dir, c.clr / MM,
                       c.edge_clr / MM, ra, rb, ra + 3.0, rb + 3.0, skip_a=ska, skip_b=skb):
                return True
        return False

    def combine(parts):
        W, V = [], []
        rep = dict(laid=0, vias=0, len_mm=0.0, trunk_mm=0.0, ends_mm=0.0, fails=[], lost=[], parts=[])
        for w_, v_, r_ in parts:
            W += w_
            V += v_
            for key in ("laid", "vias"):
                rep[key] += r_.get(key, 0)
            for key in ("len_mm", "trunk_mm", "ends_mm"):
                rep[key] = round(rep[key] + r_.get(key, 0.0), 1)
            ix = r_.get("_idx")
            if ix is not None:
                rep["fails"] += [[ix[f[0]]] + list(f[1:]) for f in r_.get("fails", [])]
                rep["lost"] += [ix[j] for j in r_.get("lost", [])]
                rep["parts"].append(len(ix))
            else:
                rep["fails"] += r_.get("fails", [])
                rep["lost"] += r_.get("lost", [])
                rep["parts"] += r_.get("parts", [])
        return W, V, rep

    def lay(idx):
        """idx: positions in `order`; lay them as the widest ribbons that fit"""
        if not idx:
            return [], [], {}
        wi = [order[j] for j in idx]
        if len(wi) == 1:
            w_, v_, r_ = lay_bundle(c, ob, sub_bundle(bd, wi), accepted, acc, vias_all, grid, prm)
            return combine([(w_, v_, dict(r_, _idx=wi))])
        for k in range(len(idx), 1, -1):
            for s_ in range(len(idx) - k + 1):
                if fits(wi[s_:s_ + k]):
                    w_, v_, r_ = lay_bundle(c, ob, sub_bundle(bd, wi[s_:s_ + k]), accepted, acc, vias_all, grid, prm)
                    out = [(w_, v_, dict(r_, _idx=wi[s_:s_ + k]))]
                    for part in (idx[:s_], idx[s_ + k:]):
                        if part:
                            out.append(lay(part))
                    return combine(out)
        return combine([lay([j]) for j in idx])

    W, V, rep = lay(list(range(n)))
    rep.update(nets=bd["nets"], wires=n, narrowed=1, lost=sorted(set(rep["lost"])))
    rep["why"] = "narrowed %s" % rep["parts"]
    return W, V, rep


def sub_bundle(bd, idx):
    return dict(bd, wires=len(idx), nets=[bd["nets"][i] for i in idx], ends_a=[bd["ends_a"][i] for i in idx],
                ends_b=[bd["ends_b"][i] for i in idx])


def merge(r0, r1, idx, kind):
    """add sub-run r1 (wires idx of the bundle) to bundle report r0"""
    r0["laid"] += r1["laid"]
    r0["vias"] = r0.get("vias", 0) + r1.get("vias", 0)
    r0["len_mm"] = round(r0.get("len_mm", 0.0) + r1.get("len_mm", 0.0), 1)
    r0["trunk_mm"] = round(r0.get("trunk_mm", 0.0) + r1.get("trunk_mm", 0.0), 1)
    r0["ends_mm"] = round(r0.get("ends_mm", 0.0) + r1.get("ends_mm", 0.0), 1)
    r0[kind] = r0.get(kind, 0) + r1["laid"]


def rescue(c, ob, bd, res, accepted, acc, vias_all, grid, prm):
    """E214 C1/C2: wires whose trunk or end failed: C2 first retries them as two half ribbons, then C1 lays each alone (guided)."""
    w0, v0, r0 = res
    lost = [i for i in r0.get("lost", []) if i not in r0.get("gone", [])]
    if not lost or "fallback" in r0:
        return res
    w0, v0 = list(w0), list(v0)
    if prm.get("c2") and len(lost) >= 2:
        h = len(lost) // 2
        left = []
        for part in (lost[:h], lost[h:]):
            if len(part) == 1:
                left += part
                continue
            sb = sub_bundle(bd, part)
            w1, v1, r1 = lay_bundle(c, ob, sb, accepted, acc, vias_all, grid, dict(prm, c1=1, c2=0))
            w0 += w1
            v0 += v1
            merge(r0, r1, part, "half")
            left += [part[j] for j in r1.get("lost", range(len(part)))] if "fallback" not in r1 else []
        lost = left
    nl = 0
    for i in lost:
        w1, v1, r1 = G.lay_bundle(c, ob, sub_bundle(bd, [i]), accepted, acc, vias_all, grid, dict(prm, k=prm.get("fk", 0.5)))
        w0 += w1
        v0 += v1
        if G.UNLOCK_ON:
            G.UNLOCK_W.update((x[0], x[1], tuple(x[2]), tuple(x[3])) for x in w1)
            G.UNLOCK_V.update((x[0], tuple(x[1])) for x in v1)
        merge(r0, r1, [i], "single")
        r0["trunk_mm"] -= r1.get("trunk_mm", 0.0)
        r0["ends_mm"] += r1.get("len_mm", 0.0)
        for f in r1["fails"]:
            r0["fails"].append([i, "guided"] + list(f[1:2]))
    r0["rescued"] = r0["laid"]
    return w0, v0, r0


def lay_all(c, ob, bundles, accepted, acc, vias_all, grid, prm):
    """E214 B1: every bundle's trunk first (longest first), then all ends, in the same order. C1/C2: then rescue the lost wires."""
    if not (prm.get("pass2") or prm.get("c1") or prm.get("c2")):
        return None
    def span(bd):
        ea, eb = bd["ends_a"], bd["ends_b"]
        return -math.dist((sum(e[0] for e in ea) / len(ea), sum(e[1] for e in ea) / len(ea)),
                          (sum(e[0] for e in eb) / len(eb), sum(e[1] for e in eb) / len(eb)))
    order = sorted(range(len(bundles)), key=lambda k: span(bundles[k])) if prm.get("pass2") else list(range(len(bundles)))
    out, pend = {}, {}
    p1 = dict(prm, _defer=1) if prm.get("pass2") else prm
    for k in order:
        r = lay_bundle(c, ob, bundles[k], accepted, acc, vias_all, grid, p1)
        if r[0] is DEFER:
            pend[k] = r
        else:
            out[k] = r
    for k in order:
        if k in pend:
            out[k] = pend[k][1]()
    if prm.get("c1") or prm.get("c2"):
        for k in order:
            out[k] = rescue(c, ob, bundles[k], out[k], accepted, acc, vias_all, grid, prm)
    return [out[k] for k in range(len(bundles))]


def main():
    a = sys.argv[1:]
    lock = "--lock" in a
    prm = dict(b=0.3, v=5.0, k=0.0, d=0.0, inner=0.0, shift=0.4, arm=0.0, pass2=0.0, far=0.0, d1=0.0, c1=0.0, c2=0.0, r=0.0, sv=0.0, fk=0.5, tl=0.0)
    for key in prm:
        if "--" + key in a:
            prm[key] = float(a[a.index("--" + key) + 1])
    pos, skip = [], False
    for x in a:
        if skip:
            skip = False
        elif x in ("--b", "--v", "--k", "--d", "--inner", "--shift", "--arm", "--pass2", "--far", "--d1", "--c1", "--c2", "--sv", "--r", "--fk", "--tl"):
            skip = True
        elif not x.startswith("--"):
            pos.append(x)
    import json
    RP.FAR = int(prm["far"])
    G.SAMENET_VIA = int(prm["sv"])
    G.MINSEG = int("--minseg" in a)
    G.UNLOCK_ON = int("--trunkonly" in a)
    print(json.dumps(G.run(pos[0], pos[1], pos[2], pos[3], lock, prm, layfn=lay_bundle, layall=lay_all)))


if __name__ == "__main__":
    main()
