"""E383: a bus trunk changes layer as a GROUP through a row of vias (one via per wire across the ribbon), planned before any wire.
Arm env PCB_E383=1 (default off; needs PCB_E329=1). plan_for() in trunk_fix.py calls augment(); trunk_fix.apply() writes the plan's "vias".
Per bus (autopsy bundle, >=3 wires): a straight ribbon between its two pin ends at the bus pitch, on the layer of its pins. Where that
layer is blocked along the ribbon (other nets' pads inside the strip) but the other layer is free, the ribbon drops through a via row
before the blocked stretch and comes back through a second row after it. Row = one via per wire, perpendicular to the ribbon at the
ribbon pitch; staggered along the ribbon when the pitch is under via + clearance. Pure python + numpy; the board is read with tools/autopsy.py."""
import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STEP = 0.25      # mm, sampling along the ribbon
LEAD = 1.0       # mm, ribbon starts this far from the pin ends (leg to the pad before it)
OFFSETS = (0.0, 1.0, -1.0, 2.0, -2.0, 3.0, -3.0, 4.5, -4.5, 6.0, -6.0, 8.0, -8.0, 11.0, -11.0, 15.0, -15.0)  # mm, ribbon slid sideways
MARGIN = 0.3     # mm, extra room between a row and the blocked stretch


def row_positions(c, u, n, pitch, via_d, clr):
    """n via centres of one row: centre c, ribbon direction u (unit), slots at `pitch` across (normal v = (-uy, ux)).
    Staggered along u in `k` phases when pitch < via_d + clr; the along step grows until every pair is >= via_d + clr apart."""
    need = via_d + clr
    v = (-u[1], u[0])
    k = 1 if pitch >= need else int(math.ceil(need / pitch))
    k = min(k, n)
    sa = 0.0
    if k > 1:
        sa = math.sqrt(max(need * need - pitch * pitch, 0.0))
    pts = []
    while True:
        pts = []
        for i in range(n):
            t = (i - (n - 1) / 2.0) * pitch
            a = (i % k) * sa - (k - 1) * sa / 2.0 if k > 1 else 0.0
            pts.append((c[0] + v[0] * t + u[0] * a, c[1] + v[1] * t + u[1] * a))
        if k == 1 or min_gap(pts) >= need - 1e-9 or sa > 10 * need:
            return pts
        sa += 0.05


def min_gap(pts):
    m = 1e9
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            m = min(m, math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]))
    return m


def _rules(inp):
    """(track width, clearance, via diameter, via drill) mm from the board's .kicad_pro Default class, else common defaults."""
    w, c, vd, vh = 0.25, 0.2, 0.6, 0.3
    pro = Path(str(inp)).with_suffix(".kicad_pro")
    try:
        for cl in json.loads(pro.read_text()).get("net_settings", {}).get("classes", []):
            if cl.get("name") == "Default":
                w, c = cl.get("track_width", w), cl.get("clearance", c)
                vd, vh = cl.get("via_diameter", vd), cl.get("via_drill", vh)
    except (OSError, ValueError):
        pass
    return float(w), float(c), float(vd), float(vh)


def _autopsy():
    import importlib.util
    sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    a = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(a)
    return a


def _blocked(pts_s, pads, layer_bit, hw, own):
    """pads in the strip: for each sample (x, y) and lateral half width hw, True when a foreign pad on `layer_bit` is within hw + its radius."""
    out = []
    for (x, y) in pts_s:
        hit = False
        for p in pads:
            if p[7] in own or not (int(p[6]) & layer_bit):
                continue
            r = max(p[2], p[3]) / 2.0
            if math.hypot(p[0] - x, p[1] - y) < hw + r:
                hit = True
                break
        out.append(hit)
    return out


def _foot_clear(pts, pads, own, rad):
    for (x, y) in pts:
        for p in pads:
            if p[7] in own:
                continue
            if math.hypot(p[0] - x, p[1] - y) < rad + max(p[2], p[3]) / 2.0:
                return False
    return True


def _leg_clear(p, q, pads, own, w, clr, lay):
    """False when the pin leg p-q on layer bit lay comes closer than w/2+clr to a foreign pad (E383: dropped legs are left to Freerouting)."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    L2 = dx * dx + dy * dy
    for pd in pads:
        if pd[7] in own or not (int(pd[6]) & lay):
            continue
        t = 0.0 if L2 < 1e-9 else max(0.0, min(1.0, ((pd[0] - p[0]) * dx + (pd[1] - p[1]) * dy) / L2))
        if math.hypot(pd[0] - p[0] - t * dx, pd[1] - p[1] - t * dy) < w / 2.0 + clr + max(pd[2], pd[3]) / 2.0:
            return False
    return True


def _find_pairs(pts, bh, bo, ns, u, n, pitch, vd, clr, pads, own, rad):
    pairs, k = [], 0
    while k < ns:
        if not bh[k]:
            k += 1
            continue
        k2 = k
        while k2 + 1 < ns and bh[k2 + 1]:
            k2 += 1
        r1 = r2 = None
        kk = k - int(MARGIN / STEP) - 1
        while kk >= 0:
            if not bh[kk] and _foot_clear(row_positions(pts[kk], u, n, pitch, vd, clr), pads, own, rad):
                r1 = kk
                break
            kk -= 1
        kk = k2 + int(MARGIN / STEP) + 1
        while kk < ns:
            if not bh[kk] and _foot_clear(row_positions(pts[kk], u, n, pitch, vd, clr), pads, own, rad):
                r2 = kk
                break
            kk += 1
        if r1 is not None and r2 is not None and not any(bo[r1:r2 + 1]) and (not pairs or r1 > pairs[-1][1]):
            pairs.append((r1, r2))
        k = k2 + 1
    return pairs


def plan_buses(inp, stored=None):
    """-> (info list per bus, new segments, vias). A bus with no valid row gets info only. `stored`: plan dict whose segments of a
    row bus's nets are replaced by the ribbon copper."""
    a = _autopsy()
    bi = a.parse_board(Path(inp))
    buses = a.find_bundles(bi, str(inp), a.ratsnest(bi, max_pads=5000))
    w, clr, vd, vh = _rules(inp)
    pads, names, layers = bi["pads"], bi["nets"], bi["layers"]
    fname, bname = layers[0], layers[-1]
    segs, vias, info = [], [], []
    for bn, b in enumerate(buses):
        n = len(b["nets"])
        rec = dict(bus=bn, nets=n, rows=0, vias_per_row=0, why="")
        info.append(rec)
        if n < 3:
            rec["why"] = "under 3 wires"
            continue
        A, B = b["ends_a"], b["ends_b"]
        ca = (sum(p[0] for p in A) / n, sum(p[1] for p in A) / n)
        cb = (sum(p[0] for p in B) / n, sum(p[1] for p in B) / n)
        L = math.hypot(cb[0] - ca[0], cb[1] - ca[1])
        if L < 2 * LEAD + 4 * STEP:
            rec["why"] = "short"
            continue
        u = ((cb[0] - ca[0]) / L, (cb[1] - ca[1]) / L)
        v = (-u[1], u[0])
        lat = lambda p: (p[0] - ca[0]) * v[0] + (p[1] - ca[1]) * v[1]
        order = sorted(range(n), key=lambda i: lat(A[i]))
        rank = {i: r for r, i in enumerate(order)}
        rb = sorted(range(n), key=lambda i: lat(B[i]))
        if any(rb[r] != order[r] for r in range(n)):
            rec["why"] = "order differs at the two ends"
            continue
        pitch = max(w + clr, min(b.get("pitch_a", 0.8) or 0.8, b.get("pitch_b", 0.8) or 0.8))
        pitch = max(pitch, w + clr)
        own = {i for i, nm in enumerate(names) if nm in set(b["nets"])}
        # layer of the bus pins: front if its pins' pads are on front
        fr = sum(1 for p in pads if p[7] in own and int(p[6]) & 1)
        bk = sum(1 for p in pads if p[7] in own and int(p[6]) & 2)
        home, other = (1, 2) if fr >= bk else (2, 1)
        hw = (n - 1) / 2.0 * pitch + w / 2.0 + clr
        ns = int((L - 2 * LEAD) / STEP) + 1
        ss = [LEAD + k * STEP for k in range(ns)]
        rad = vd / 2.0 + clr
        pairs, off, free0 = [], 0.0, False
        for off in OFFSETS:
            pts = [(ca[0] + u[0] * s_ + v[0] * off, ca[1] + u[1] * s_ + v[1] * off) for s_ in ss]
            bh = _blocked(pts, pads, home, hw, own)
            if not any(bh):
                if off == 0.0:
                    free0 = True
                    break
                continue
            bo = _blocked(pts, pads, other, hw, own)
            pairs = _find_pairs(pts, bh, bo, ns, u, n, pitch, vd, clr, pads, own, rad)
            if pairs:
                break
        if free0:
            rec["why"] = "home layer free"
            continue
        if not pairs:
            nb = sum(bo[k] for k in range(ns) if bh[k])
            nh = sum(bh)
            rec["why"] = "blocked; other layer also blocked on %d of %d home-blocked samples" % (nb, nh) if nb else "blocked; no clear spot for a row"
            rec["why_kind"] = "other_layer" if nb else "no_spot"
            continue
        rec.update(rows=2 * len(pairs), vias_per_row=n, why="ok", pitch=round(pitch, 3),
                   staggered=pitch < vd + clr, lengths=[round((r2 - r1) * STEP, 2) for r1, r2 in pairs])
        # ribbon copper: pin leg -> trunk start -> (row, other layer, row)* -> trunk end -> pin leg
        names_by_wire = list(b["nets"])
        for i in range(n):
            t = (rank[i] - (n - 1) / 2.0) * pitch + off
            ta = (ca[0] + v[0] * t + u[0] * LEAD, ca[1] + v[1] * t + u[1] * LEAD)
            tb = (cb[0] + v[0] * t - u[0] * LEAD, cb[1] + v[1] * t - u[1] * LEAD)
            cur, curl = ta, home
            wl = lambda lay: fname if lay == 1 else bname
            net = names_by_wire[i]

            def add(p, q, lay):
                if math.hypot(q[0] - p[0], q[1] - p[1]) > 1e-4:
                    segs.append(dict(net=net, layer=wl(lay), w=w, a=[round(p[0], 4), round(p[1], 4)], b=[round(q[0], 4), round(q[1], 4)]))
            if _leg_clear(tuple(A[i]), ta, pads, own, w, clr, home):
                add(tuple(A[i]), ta, home)
            for (r1, r2) in pairs:
                v1 = row_positions(pts[r1], u, n, pitch, vd, clr)[rank[i]]
                v2 = row_positions(pts[r2], u, n, pitch, vd, clr)[rank[i]]
                add(cur, v1, home)
                add(v1, v2, other)
                for q in (v1, v2):
                    vias.append(dict(net=net, x=round(q[0], 4), y=round(q[1], 4), dia=vd, drill=vh))
                cur = v2
            add(cur, tb, home)
            if _leg_clear(tb, tuple(B[i]), pads, own, w, clr, home):
                add(tb, tuple(B[i]), home)
    return info, segs, vias


def augment(inp, base_plan, out_dir):
    """Path of a plan json = the stored plan (or none) with the row buses' trunks replaced by ribbon copper + "vias"; None if no bus has a row."""
    info, segs, vias = plan_buses(inp)
    print("E383 via rows:", json.dumps(summary(info)), flush=True)
    if not vias:
        return base_plan
    base = json.loads(Path(base_plan).read_text()) if base_plan else {"segments": [], "stats": {}}
    row_nets = {s["net"] for s in segs}
    base["segments"] = [s for s in base["segments"] if s["net"] not in row_nets] + segs
    base["vias"] = vias
    base["e383"] = summary(info)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    f = out / "plan-e383.json"
    f.write_text(json.dumps(base))
    return str(f)


def summary(info):
    ok = [r for r in info if r["rows"]]
    return dict(buses=len(info), buses_with_row=len(ok), rows=sum(r["rows"] for r in ok), vias=sum(r["rows"] * r["vias_per_row"] for r in ok),
                vias_per_row=sorted({r["vias_per_row"] for r in ok}))


if __name__ == "__main__":
    i, s, v = plan_buses(sys.argv[1])
    print(json.dumps(dict(summary=summary(i), buses=i)))
