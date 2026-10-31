"""E258 step 1, part 1: build the stand-in input. Informational.
Per bundle (>= 3 two-pin signal nets, pins in a line at both ends, same lane order at both ends): k short stubs from the
pins to k lanes at a mouth (lane pitch = wire + clearance), locked; the bundle's pads and stubs get no net (obstacles);
one stand-in net S<i> with a square pad at each mouth, class width = the k lanes' span. Writes
runs/builder/e258/<tag>/{input.kicad_pcb,input.kicad_pro,plan.json}.
usage: python3 scripts/e258_build.py <board dir name under dev-v2-rs2>"""
import importlib.util, json, math, os, shutil, sys
from pathlib import Path
import pcbnew

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e256_lib  # noqa: E402
import e257_snap as sn  # noqa: E402
spec = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
ap = importlib.util.module_from_spec(spec)
sys.modules["autopsy"] = ap
spec.loader.exec_module(ap)
RUN = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2"
OUT = ROOT / "runs/builder/e258"
MM = pcbnew.FromMM


def seg_d(p, q, r, s):
    """min distance between segments pq and rs (sampled, fine for short stubs)."""
    best = 1e9
    n = 20
    for i in range(n + 1):
        x, y = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
        best = min(best, ap._pt_seg(x, y, (r[0], r[1], s[0], s[1])))
    return best


def rect_d(x, y, p):
    """distance from point to the oriented rectangle pad p (0 inside)."""
    a = math.radians(p[4])
    dx, dy = x - p[0], y - p[1]
    lx, ly = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
    qx, qy = max(abs(lx) - p[2] / 2, 0), max(abs(ly) - p[3] / 2, 0)
    return math.hypot(qx, qy)


class Chk:
    def __init__(self, bi, ownnets, nl):
        self.idx = sn.Index(bi["tracks"], bi["vias"], [], bi["nets"], nl, bi["edges"])
        self.pads = [p for p in bi["pads"] if p[7] not in ownnets]

    def ok(self, layer, x, y, hw, clr):
        if not self.idx.ok(layer, x, y, hw, clr, "__x__"):
            return False
        for p in self.pads:
            if p[6] >> layer & 1 and abs(p[0] - x) < 6 and abs(p[1] - y) < 6 and rect_d(x, y, p) < hw + clr:
                return False
        return True

    def seg_ok(self, layer, a, b, hw, clr):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.1))
        return all(self.ok(layer, a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, hw, clr) for i in range(n + 1))


def side(pins, toward):
    """pins in a line -> (centroid, outward unit normal toward `toward`, tangent) or None."""
    k = len(pins)
    cx = sum(p[0] for p in pins) / k
    cy = sum(p[1] for p in pins) / k
    sxx = sum((p[0] - cx) ** 2 for p in pins)
    syy = sum((p[1] - cy) ** 2 for p in pins)
    sxy = sum((p[0] - cx) * (p[1] - cy) for p in pins)
    th = 0.5 * math.atan2(2 * sxy, sxx - syy)
    t = (math.cos(th), math.sin(th))
    perp = max(abs(-(p[0] - cx) * t[1] + (p[1] - cy) * t[0]) for p in pins)
    if perp > 0.15:
        return None
    nrm = (-t[1], t[0])
    if nrm[0] * (toward[0] - cx) + nrm[1] * (toward[1] - cy) < 0:
        nrm = (-nrm[0], -nrm[1])
    return (cx, cy), nrm


def main(name):
    d = RUN / name / "s0"
    src = e256_lib.norm_path(d / "input.kicad_pcb")
    inp = str(d / "input.kicad_pcb")
    bi = ap.parse_board(src)
    bundles = ap.find_bundles(bi, str(src), ap.ratsnest(bi, max_pads=5000))
    rules = ap.board_rules(inp)
    clr = rules["clearance"]
    w = max(0.2, rules.get("default_width") or 0.2)
    pl0 = w + clr + 0.01
    nl = len(bi["layers"])
    board = pcbnew.LoadBoard(str(d / "input.kicad_pcb"))
    pads_by_net = {}
    for p in board.GetPads():
        pads_by_net.setdefault(p.GetNetname(), []).append(p)
    nets_idx = {n: i for i, n in enumerate(bi["nets"])}
    owner, taken = {}, set()
    plan, skipped = [], []
    placed_stubs, placed_pads = [], []
    for bidx, bd in enumerate(bundles):
        nets = [n for n in bd["nets"] if n and (len(pads_by_net.get(n, [])) >= 2 if os.environ.get("E258_MULTI") else len(pads_by_net.get(n, [])) == 2) and n not in owner]
        k = len(nets)
        pl = max(pl0, min(bd["pitch_a"], bd["pitch_b"]))
        if k < 3:
            skipped.append((bidx, "k<3"))
            continue
        ends = {}
        for n in bd["nets"]:
            if n in nets:
                i = bd["nets"].index(n)
                ends[n] = (bd["ends_a"][min(i, len(bd["ends_a"]) - 1)], bd["ends_b"][min(i, len(bd["ends_b"]) - 1)])
        pa = [ends[n][0] for n in nets]
        pb = [ends[n][1] for n in nets]
        ca = (sum(p[0] for p in pa) / k, sum(p[1] for p in pa) / k)
        cb = (sum(p[0] for p in pb) / k, sum(p[1] for p in pb) / k)
        sa, sb_ = side(pa, cb), side(pb, ca)
        if not sa or not sb_:
            skipped.append((bidx, "not a line"))
            continue
        (ca, ua), (cb, ub) = sa, sb_
        na = (-ua[1], ua[0])
        nb = (ub[1], -ub[0])  # left normal of the arriving direction -ub
        # lane order from A pins along na, check B pins give the same order along nb
        ra = sorted(range(k), key=lambda i: na[0] * pa[i][0] + na[1] * pa[i][1])
        rb = sorted(range(k), key=lambda i: nb[0] * pb[i][0] + nb[1] * pb[i][1])
        if ra != rb:
            skipped.append((bidx, "order twists"))
            continue
        off = {}
        for r, i in enumerate(ra):
            off[i] = (r - (k - 1) / 2) * pl
        W = (k - 1) * pl + w
        # pad extents -> mouth distance
        def ext(pins, c, u, ns):
            e = 0
            for n in ns:
                for p in pads_by_net[n]:
                    sz = p.GetSize()
                    e = max(e, math.hypot(pcbnew.ToMM(sz.x), pcbnew.ToMM(sz.y)) / 2)
            return e
        dA = ext(pa, ca, ua, nets) + 0.5
        dB = ext(pb, cb, ub, nets) + 0.5
        gapS = W / 2 + clr + w / 2 + 0.05
        Qa = [(ca[0] + ua[0] * dA + na[0] * off[i], ca[1] + ua[1] * dA + na[1] * off[i]) for i in range(k)]
        Qb = [(cb[0] + ub[0] * dB + nb[0] * off[i], cb[1] + ub[1] * dB + nb[1] * off[i]) for i in range(k)]
        Pa = (ca[0] + ua[0] * (dA + gapS), ca[1] + ua[1] * (dA + gapS))
        Pb = (cb[0] + ub[0] * (dB + gapS), cb[1] + ub[1] * (dB + gapS))
        # stub layer: the layer of the bundle's pads at each end (SMD) else F.Cu
        def lay(ns):
            ls = set()
            for n in ns:
                for p in pads_by_net[n]:
                    ls.add(p.GetLayer() if not p.HasHole() else 0)
            return ls
        la = {pads_by_net[n][0].GetLayer() if not pads_by_net[n][0].HasHole() else 0 for n in nets}
        # which pad of the net is at A: nearest to the A end
        own_pads = set()
        pad_end = {}
        for j, n in enumerate(nets):
            ps = pads_by_net[n]
            def dd(p, e):
                pos = p.GetPosition()
                return math.hypot(pcbnew.ToMM(pos.x) - e[0], pcbnew.ToMM(pos.y) - e[1])
            pA = min(ps, key=lambda p: dd(p, pa[j]))
            pB = min([p for p in ps if p is not pA], key=lambda p: dd(p, pb[j]))
            pad_end[n] = (pA, pB)
            own_pads.update((id(pA), id(pB)))
        layA = {pad_end[n][0].GetLayer() if not pad_end[n][0].HasHole() else 0 for n in nets}
        layB = {pad_end[n][1].GetLayer() if not pad_end[n][1].HasHole() else 0 for n in nets}
        if len(layA) > 1 or len(layB) > 1:
            skipped.append((bidx, "mixed pad layers"))
            continue
        LA, LB = layA.pop(), layB.pop()
        # obstacles: input pads except this bundle's, input tracks
        ownnets = {nets_idx[n] for n in nets}
        idx = Chk(bi, ownnets, nl)
        bad = None
        stubs = []
        gapS = W / 2 + clr + w / 2 + 0.05
        ends_cfg = (("a", pa, ca, ua, na, LA), ("b", pb, cb, ub, nb, LB))
        sol = {}
        for (e, pins, c, u, nv, L) in ends_cfg:
            LL = L if L < nl else 0
            reason = "stub blocked"
            for S0 in (0.0, 0.4, 0.9, 1.6, 2.5):
                for F in (0.3, 0.6, 1.0, 1.6):
                    S = (dA if e == "a" else dB) - 0.5 + S0 + 0.3
                    dm = S + F
                    Q = [(c[0] + u[0] * dm + nv[0] * off[i], c[1] + u[1] * dm + nv[1] * off[i]) for i in range(k)]
                    R = [(pins[i][0] + u[0] * S, pins[i][1] + u[1] * S) for i in range(k)]
                    P = (c[0] + u[0] * (dm + gapS), c[1] + u[1] * (dm + gapS))
                    segs = []
                    for j in range(k):
                        segs.append((nets[j], pins[j], R[j], L))
                        if math.hypot(Q[j][0] - R[j][0], Q[j][1] - R[j][1]) > 1e-3:
                            segs.append((nets[j], R[j], Q[j], L))
                    r = None
                    for (n_, x, y, L_) in segs:
                        if not idx.seg_ok(LL, x, y, w / 2, clr):
                            r = "stub blocked"
                            break
                        if any(o[2] == L and seg_d(x, y, o[0], o[1]) < w + clr for o in placed_stubs):
                            r = "stub vs stub"
                            break
                    if r is None:
                        for i1 in range(len(segs)):
                            for i2 in range(i1 + 1, len(segs)):
                                if segs[i1][0] != segs[i2][0] and seg_d(segs[i1][1], segs[i1][2], segs[i2][1], segs[i2][2]) < w + clr - 1e-6:
                                    r = "stub vs stub"
                    if r is None:
                        if not idx.ok(L, P[0], P[1], W / 2, clr):
                            r = "S pad blocked"
                        elif any(math.hypot(P[0] - o[0][0], P[1] - o[0][1]) < W / 2 + o[1] / 2 + clr for o in placed_pads):
                            r = "S pad vs S pad"
                        elif any(o[2] == L and ap._pt_seg(P[0], P[1], (o[0][0], o[0][1], o[1][0], o[1][1])) < W / 2 + clr + w / 2 for o in placed_stubs):
                            r = "S pad vs stub"
                        elif any(ap._pt_seg(P[0], P[1], (x[0], x[1], y[0], y[1])) < W / 2 + clr + w / 2 for (_, x, y, _) in segs if _ is not None and False):
                            r = "S pad vs stub"
                    if r is None:
                        sol[e] = (Q, P, segs)
                        break
                    reason = r
                if e in sol:
                    break
            if e not in sol:
                bad = reason
        if not bad:
            Qa, Pa, sa_ = sol["a"]
            Qb, Pb, sb2 = sol["b"]
            stubs = sa_ + sb2
        if bad:
            skipped.append((bidx, bad))
            continue
        for s in stubs:
            placed_stubs.append((s[1], s[2], s[3]))
        placed_pads.append((Pa, W))
        placed_pads.append((Pb, W))
        for n in nets:
            owner[n] = len(plan)
        plan.append({"i": len(plan), "bidx": bidx, "nets": nets, "S": "E258_S%d" % len(plan), "w": w, "pl": pl, "W": W,
                     "off": [off[i] for i in range(k)], "pins_a": pa, "pins_b": pb, "Qa": Qa, "Qb": Qb, "Pa": Pa,
                     "Pb": Pb, "LA": LA, "LB": LB, "stubs": [[s[0], s[1], s[2], s[3]] for s in stubs],
                     "pad_nets": {n: [[p.GetParentFootprint().GetReference(), p.GetNumber()] for p in pad_end[n]] for n in nets}})
    # ---- write the modified board
    tag = name.replace("pcbench__", "")
    od = OUT / tag
    od.mkdir(parents=True, exist_ok=True)
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference("E258")
    fp.SetFPID(pcbnew.LIB_ID("E258", "standin"))
    board.Add(fp)
    for P in plan:
        net = pcbnew.NETINFO_ITEM(board, P["S"])
        board.Add(net)
        for end, pos, L in (("a", P["Pa"], P["LA"]), ("b", P["Pb"], P["LB"])):
            pad = pcbnew.PAD(fp)
            pad.SetShape(pcbnew.PAD_SHAPE_RECT)
            pad.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
            pad.SetSize(pcbnew.VECTOR2I(MM(P["W"]), MM(P["W"])))
            ls = pcbnew.LSET()
            ls.AddLayer(L)
            pad.SetLayerSet(ls)
            pad.SetPosition(pcbnew.VECTOR2I(MM(pos[0]), MM(pos[1])))
            pad.SetNumber(P["S"] + end)
            pad.SetNet(net)
            fp.Add(pad)
        for n, pin, Q, L in P["stubs"]:
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcbnew.VECTOR2I(MM(pin[0]), MM(pin[1])))
            t.SetEnd(pcbnew.VECTOR2I(MM(Q[0]), MM(Q[1])))
            t.SetWidth(MM(P["w"]))
            t.SetLayer(L)
            t.SetNetCode(0)
            t.SetLocked(True)
            board.Add(t)
        for n in P["nets"]:
            for rf, pn in P["pad_nets"][n]:
                for p in pads_by_net[n]:
                    if p.GetParentFootprint().GetReference() == rf and p.GetNumber() == pn:
                        p.SetNetCode(0)
    pcbnew.SaveBoard(str(od / "input.kicad_pcb"), board)
    pro = json.loads((d / "input.kicad_pro").read_text())
    ns = pro["net_settings"]
    base = dict(ns["classes"][0])
    for P in plan:
        c = dict(base)
        c.update(name="E258_%d" % P["i"], track_width=round(P["W"], 4), priority=0)
        ns["classes"].append(c)
        ns.setdefault("netclass_patterns", []).append({"netclass": c["name"], "pattern": P["S"]})
    (od / "input.kicad_pro").write_text(json.dumps(pro, indent=2))
    (od / "plan.json").write_text(json.dumps({"board": name, "plan": plan, "skipped": skipped}))
    print(json.dumps({"board": tag, "bundles": len(bundles), "kept": len(plan), "wires": sum(len(p["nets"]) for p in plan),
                      "skipped": {s[1]: sum(1 for x in skipped if x[1] == s[1]) for s in skipped}}))


if __name__ == "__main__":
    main(sys.argv[1])
