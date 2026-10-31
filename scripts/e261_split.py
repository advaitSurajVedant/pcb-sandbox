"""E258 step 1, part 2: split each routed stand-in net into its k wires and a row of vias; restore nets. Informational.
usage: python3 scripts/e261_split.py <tag>  -> runs/builder/e261/<tag>/final.kicad_pcb, report.json"""
import json, math, sys
from pathlib import Path
import pcbnew

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e255_split as e5  # noqa: E402

ap = e5.ap
MM, TO = pcbnew.FromMM, pcbnew.ToMM
EPS = 0.02


def pt(v):
    return (TO(v.x), TO(v.y))


def walk(segs, vias, start):
    """ordered nodes [(x, y, layer_in, layer_out)] from the point nearest `start` along the S copper; None if broken."""
    pts = [(a, b) for a, b, _, _ in segs]
    allp = [p for s in pts for p in s]
    if not allp:
        return None
    cur = min(allp, key=lambda p: math.hypot(p[0] - start[0], p[1] - start[1]))
    if math.hypot(cur[0] - start[0], cur[1] - start[1]) > 0.5:
        return None
    used = set()
    nodes = []
    layer = None
    while True:
        nxt = None
        for i, (a, b, L, _) in enumerate(segs):
            if i in used:
                continue
            for p, q in ((a, b), (b, a)):
                if math.hypot(p[0] - cur[0], p[1] - cur[1]) < EPS:
                    if nxt is None or (layer is not None and L == layer):
                        nxt = (i, q, L)
        if nxt is None:
            nodes.append([cur[0], cur[1], layer, None])
            break
        used.add(nxt[0])
        nodes.append([cur[0], cur[1], layer, nxt[2]])
        layer, cur = nxt[2], nxt[1]
    if len(used) != len(segs):
        return None
    # merge zero-length / collinear dup nodes
    out = [nodes[0]]
    for n in nodes[1:]:
        if math.hypot(n[0] - out[-1][0], n[1] - out[-1][1]) < EPS:
            out[-1][2] = out[-1][2] if out[-1][2] is not None else n[2]
            out[-1][3] = n[3]
        else:
            out.append(n)
    return out


def offset_path(nodes, o):
    n = len(nodes)
    dirs = []
    for i in range(n - 1):
        dx, dy = nodes[i + 1][0] - nodes[i][0], nodes[i + 1][1] - nodes[i][1]
        L = math.hypot(dx, dy) or 1.0
        dirs.append((dx / L, dy / L))
    res = []
    for i in range(n):
        d1 = dirs[i - 1] if i > 0 else dirs[0]
        d2 = dirs[i] if i < n - 1 else dirs[-1]
        n1, n2 = (-d1[1], d1[0]), (-d2[1], d2[0])
        dot = d1[0] * d2[0] + d1[1] * d2[1]
        k = 1 / max(1 + dot, 0.35)
        res.append((nodes[i][0] + o * (n1[0] + n2[0]) * k, nodes[i][1] + o * (n1[1] + n2[1]) * k))
    return res, dirs


def main(tag):
    d = ROOT / "runs/builder/e261" / tag
    plan = json.loads((d / "plan.json").read_text())
    name = plan["board"]
    P = plan["plan"]
    board = pcbnew.LoadBoard(str(d / "out.kicad_pcb"))
    lay = {board.GetLayerName(i): i for i in range(64)}
    byname = {}
    for p in board.GetPads():
        byname[(p.GetParentFootprint().GetReference(), p.GetNumber())] = p
    rep = {"board": tag, "standins": len(P), "routed": 0, "split": 0, "wires": 0, "vias_rows": 0, "why": {}}
    drop = []
    new_tracks, new_vias = [], []
    for s in P:
        tr = [t for t in board.GetTracks() if t.GetNetname() == s["S"]]
        segs = [(pt(t.GetStart()), pt(t.GetEnd()), t.GetLayer(), t.GetWidth()) for t in tr if t.GetClass() == "PCB_TRACK"]
        vias = [(pt(t.GetPosition()), TO(t.GetWidth(0)), TO(t.GetDrill())) for t in tr if t.GetClass() == "PCB_VIA"]
        drop += tr
        if not segs:
            rep["why"]["unrouted"] = rep["why"].get("unrouted", 0) + 1
            continue
        rep["routed"] += 1
        nodes = walk(segs, vias, s["Pa"])
        if not nodes or math.hypot(nodes[-1][0] - s["Pb"][0], nodes[-1][1] - s["Pb"][1]) > 0.5:
            rep["why"]["path broken"] = rep["why"].get("path broken", 0) + 1
            continue
        # via flags: node where layer_in != layer_out
        k = len(s["nets"])
        vd = vias[0][1] if vias else 0.75
        vdr = vias[0][2] if vias else 0.4
        Dv = vd + 0.2 + 0.05
        m = max(1, math.ceil(Dv / s["pl"]))
        rank = sorted(range(k), key=lambda i: s["off"][i])
        lane_tr, lane_vi = [], []
        for i in range(k):
            o = s["off"][i]
            r = rank.index(i)
            op, dirs = offset_path(nodes, o)
            net = s["nets"][i]
            cur = (s["Qa"][i], s["LA"])
            pts_ = [(s["Qa"][i], s["LA"])]
            layer = s["LA"]
            # walk nodes; insert vias (staggered back along incoming dir)
            seq = [s["Qa"][i]]
            segsx = []
            last = s["Qa"][i]
            for j, nd in enumerate(nodes):
                p = op[j]
                if nd[2] is not None and nd[3] is not None and nd[2] != nd[3] and j > 0:
                    dprev = dirs[j - 1]
                    back = (r % m) * Dv
                    segl = math.hypot(p[0] - op[j - 1][0], p[1] - op[j - 1][1])
                    back = min(back, max(0.0, segl - 0.3))
                    vp = (p[0] - dprev[0] * back, p[1] - dprev[1] * back)
                    segsx.append((last, vp, layer))
                    lane_vi.append((vp, net))
                    layer = nd[3]
                    segsx.append((vp, p, layer))
                    last = p
                else:
                    if j == 0:
                        segsx.append((last, p, layer))
                        layer = nd[3] if nd[3] is not None else layer
                        # a via at the first node (S starts on another layer than the pad)
                        last = p
                    else:
                        segsx.append((last, p, layer))
                        last = p
            segsx.append((last, s["Qb"][i], layer))
            for a, b, L in segsx:
                if math.hypot(a[0] - b[0], a[1] - b[1]) > 1e-4:
                    lane_tr.append((a, b, L, net))
        # lanes must start/end on the pad layers: if the last layer != LB add a via at Qb? flag instead
        last_layer = nodes[-1][2]
        if last_layer != s["LB"]:
            rep["why"]["ends on other layer"] = rep["why"].get("ends on other layer", 0) + 1
            continue
        for a, b, L, net in lane_tr:
            new_tracks.append((a, b, L, s["w"], net))
        for p, net in lane_vi:
            new_vias.append((p, vd, vdr, net))
        rep["split"] += 1
        rep.setdefault("ok_bidx", []).append(s["bidx"])
        rep["wires"] += k
        rep["vias_rows"] += len({round(v[0][0], 1) for v in lane_vi if True}) and 1
    # restore pad nets, drop the no-net stubs, add everything back with its net
    netinfo = board.GetNetInfo()
    # nets whose pads all moved to the stand-in vanish on save: recreate them (fix for E258 step 3: wires were net-less)
    for s in P:
        for n in s["nets"]:
            ni = netinfo.GetNetItem(n)
            if ni is None or ni.GetNetCode() == 0 or ni.GetNetname() != n:
                ni = pcbnew.NETINFO_ITEM(board, n)
                board.Add(ni)
    for s in P:
        for n, ends in s["pad_nets"].items():
            ni = netinfo.GetNetItem(n)
            for e in ends:
                byname[tuple(e)].SetNet(ni)
        for n, pin, Q, L in s["stubs"]:
            pass
    stubs_rm = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK" and t.GetNetCode() == 0 and t.IsLocked()]
    done_nets = set()
    for s in P:
        ok = any(abs(t[0][0] - s["Qa"][0][0]) < 0.01 for t in new_tracks) or True
    for t in drop:
        board.Remove(t)
    for t in stubs_rm:
        board.Remove(t)
    splitnets = {t[4] for t in new_tracks}
    for s in P:
        for n, pin, Q, L in s["stubs"]:
            if n in splitnets:
                new_tracks.append((tuple(pin), tuple(Q), L, s["w"], n))
    for a, b, L, w, net in new_tracks:
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(pcbnew.VECTOR2I(MM(a[0]), MM(a[1])))
        t.SetEnd(pcbnew.VECTOR2I(MM(b[0]), MM(b[1])))
        t.SetWidth(MM(w))
        t.SetLayer(L)
        t.SetNet(netinfo.GetNetItem(net))
        board.Add(t)
    for p, vd, vdr, net in new_vias:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(MM(p[0]), MM(p[1])))
        v.SetWidth(MM(vd))
        v.SetDrill(MM(vdr))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(netinfo.GetNetItem(net))
        board.Add(v)
    for fp in list(board.GetFootprints()):
        if fp.GetReference() == "E261":
            board.Remove(fp)
    pcbnew.SaveBoard(str(d / "final.kicad_pcb"), board)
    # metrics
    res = e5.run(name, rt_override=d / "final.kicad_pcb")
    base = e5.run(name)
    rep["kept_mm"] = round(sum(r["K"] for r in res["rows"]), 1) if "rows" in res else res
    rep["v40_kept_mm"] = round(sum(r["K"] for r in base["rows"]), 1) if "rows" in base else base
    inp = e5.RUN / name / "s0" / "input.kicad_pcb"
    bf = ap.parse_board(d / "final.kicad_pcb")
    rep["opens"] = len(ap.ratsnest(bf, max_pads=5000))
    bb = ap.parse_board(e5.RUN / name / "s0" / "routed.kicad_pcb")
    rep["v40_opens"] = len(ap.ratsnest(bb, max_pads=5000))
    (d / "report.json").write_text(json.dumps(rep))
    print(json.dumps(rep))


if __name__ == "__main__":
    main(sys.argv[1])
