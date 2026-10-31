"""E264 step 1 part A (static, informational): per bundle (>=2 two-pin nets) find each pin's stub with the own two-layer
A* (router/learn/viaspot/maze_finisher.astar on autopsy.Grid) from the pad to its lane at a mouth past the pin row.
Writes runs/builder/e261/<tag>/stubs.json and prints one JSON line.  usage: python3 scripts/e261_stubs.py <tag>"""
import json, math, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import e256_lib, e255_split as e5  # noqa: E402
import e258_build as B  # noqa: E402
from router.learn.viaspot.maze_finisher import astar  # noqa: E402

ap = B.ap
OUT = ROOT / "runs/builder/e264"


def write_board(d, od, plan, name, cur, active):
    import pcbnew
    MM = pcbnew.FromMM
    board = pcbnew.LoadBoard(str(cur))
    for p_ in board.GetPads():
        if p_.GetNetname() not in active:
            p_.SetNetCode(0)
    for t_ in board.GetTracks():
        if t_.GetNetname() not in active:
            t_.SetNetCode(0)
    padsl = list(board.GetPads())
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference("E264")
    fp.SetFPID(pcbnew.LIB_ID("E264", "standin"))
    board.Add(fp)
    for P in plan:
        pn_ = {}
        for n, poss in P["pad_pos"].items():
            lst = []
            for pos in poss:
                cand = [p for p in padsl if p.GetNetname() == n]
                b = min(cand, key=lambda p: math.hypot(pcbnew.ToMM(p.GetPosition().x) - pos[0], pcbnew.ToMM(p.GetPosition().y) - pos[1]))
                lst.append([b.GetParentFootprint().GetReference(), b.GetNumber()])
                b.SetNetCode(0)
            pn_[n] = lst
        P["pad_nets"] = pn_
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
        for n, a, b, L in P["stubs"]:
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcbnew.VECTOR2I(MM(a[0]), MM(a[1])))
            t.SetEnd(pcbnew.VECTOR2I(MM(b[0]), MM(b[1])))
            t.SetWidth(MM(P["w"]))
            t.SetLayer(L)
            t.SetNetCode(0)
            t.SetLocked(True)
            board.Add(t)
    pcbnew.SaveBoard(str(od / "input.kicad_pcb"), board)
    pro = json.loads((d / "input.kicad_pro").read_text())
    ns = pro["net_settings"]
    base = dict(ns["classes"][0])
    for P in plan:
        c = dict(base)
        c.update(name="E264_%d" % P["i"], track_width=round(P["W"], 4), priority=0)
        ns["classes"].append(c)
        ns.setdefault("netclass_patterns", []).append({"netclass": c["name"], "pattern": P["S"]})
    (od / "input.kicad_pro").write_text(json.dumps(pro, indent=2))
    (od / "plan.json").write_text(json.dumps({"board": name, "plan": plan, "skipped": []}))


KEEP = None


def main(tag):
    # usage: e264_build.py <tag> <bidx> <ripped board> <out dir> <json: list of ripped net names>
    bidx = int(sys.argv[2]); cur = Path(sys.argv[3]); od = Path(sys.argv[4])
    ripped = json.loads(Path(sys.argv[5]).read_text())
    name = "pcbench__" + tag
    d = B.RUN / name / "s0"
    src = e256_lib.norm_path(d / "input.kicad_pcb")
    bi = ap.parse_board(src)
    seg = ap.ratsnest(bi, max_pads=5000)
    bundles = ap.find_bundles(bi, str(src), seg, min_size=2)
    rules = ap.board_rules(str(d / "input.kicad_pcb"))
    clr = rules["clearance"]
    w = max(0.2, rules.get("default_width") or 0.2)
    nl = len(bi["layers"])
    des = ap.parse_board(e256_lib.norm_path(ap._designer(ROOT, name)))
    db = ap._segs_by_net(des)
    nets_idx = {n: i for i, n in enumerate(bi["nets"])}
    pads_of = {}
    for p in bi["pads"]:
        if p[7]:
            pads_of.setdefault(bi["nets"][p[7]], []).append(p)
    bir = ap.parse_board(cur)
    nets_idx = {n: i for i, n in enumerate(bir["nets"])}
    gr = ap.Grid(bir, clr, w, rules["via"], rules["edge_clearance"])
    owner, rows, plan = {}, [], []
    for i, bd in enumerate(bundles):
        for n in bd["nets"]:
            owner.setdefault(n, i)
    for i, bd in enumerate(bundles):
        nets = [n for n in bd["nets"] if n and len(pads_of.get(n, [])) == 2 and owner[n] == i]
        pp = min(bd["pitch_a"], bd["pitch_b"])
        D = sum(ap._side_by_side(db.get(a), db.get(b), pitch=pp) for a, b in zip(bd["nets"], bd["nets"][1:])
                if owner.get(a) == i and owner.get(b) == i)
        row = {"i": i, "wires": len(nets), "D": round(D, 1), "ok": False, "why": ""}
        rows.append(row)
        if i != bidx:
            row["why"] = "other"
            continue
        k = len(nets)
        if k < 2:
            row["why"] = "k<2 two-pin"
            continue
        ends = {}
        for n in nets:
            j = bd["nets"].index(n)
            ends[n] = (bd["ends_a"][min(j, len(bd["ends_a"]) - 1)], bd["ends_b"][min(j, len(bd["ends_b"]) - 1)])
        pa = [ends[n][0] for n in nets]; pb = [ends[n][1] for n in nets]
        ca = (sum(p[0] for p in pa) / k, sum(p[1] for p in pa) / k)
        cb = (sum(p[0] for p in pb) / k, sum(p[1] for p in pb) / k)
        sa, sb = B.side(pa, cb), B.side(pb, ca)
        if not sa or not sb:
            row["why"] = "not a line"
            continue
        (ca, ua), (cb, ub) = sa, sb
        na, nb = (-ua[1], ua[0]), (ub[1], -ub[0])
        ra = sorted(range(k), key=lambda t: na[0] * pa[t][0] + na[1] * pa[t][1])
        rb = sorted(range(k), key=lambda t: nb[0] * pb[t][0] + nb[1] * pb[t][1])
        row["order"] = "same" if ra == rb else ("mirrored" if ra == rb[::-1] else "twist")
        pl = max(w + clr + 0.01, pp)
        off = {t: (r - (k - 1) / 2) * pl for r, t in enumerate(ra)}
        W = (k - 1) * pl + w
        gapS = W / 2 + clr + w / 2 + 0.05
        ext = 0.0
        for n in nets:
            for p in pads_of[n]:
                ext = max(ext, math.hypot(p[2], p[3]) / 2)
        endres, why = {}, ""
        for e, pins, c, u, nv in (("a", pa, ca, ua, na), ("b", pb, cb, ub, nb)):
            done = False
            for mouth, Lsel in [(m_, l_) for m_ in (0.5, 1.0, 1.6, 2.4, 3.4) for l_ in range(nl)]:
                dm = ext + mouth
                Q = [(c[0] + u[0] * dm + nv[0] * off[t], c[1] + u[1] * dm + nv[1] * off[t]) for t in range(k)]
                P = (c[0] + u[0] * (dm + gapS), c[1] + u[1] * (dm + gapS))
                saved = [(L, gr.full[L].copy()) for L in range(nl)]
                paths = []
                good = True
                pw = []
                for t, n in enumerate(nets):
                    kk = nets_idx[n]
                    pad = ap._pad_at(pads_of[n], pins[t][0], pins[t][1])
                    if pad is None:
                        good, why = False, "pad not found"; break
                    st = set()
                    gy, gx = gr.cell(pad[0], pad[1])
                    for L in range(nl):
                        if pad[6] >> L & 1:
                            for dy in range(-3, 4):
                                for dx in range(-3, 4):
                                    y, x = gy + dy, gx + dx
                                    if 0 <= y < gr.H and 0 <= x < gr.W and gr.full[L][y, x] in (0, kk):
                                        st.add((L, y, x)); break
                                else:
                                    continue
                                break
                    qy, qx = gr.cell(Q[t][0], Q[t][1])
                    gl = {(L, qy, qx) for L in range(nl) if gr.full[L][qy, qx] in (0, kk, -7)}
                    st = {c for c in st if c[0] == Lsel}; gl = {c for c in gl if c[0] == Lsel}
                    if not st or not gl:
                        good, why = False, "stub blocked"; break
                    my = 12.0
                    cy0, cx0 = gr.cell(min(pad[0], Q[t][0]) - my, min(pad[1], Q[t][1]) - my)
                    cy1, cx1 = gr.cell(max(pad[0], Q[t][0]) + my, max(pad[1], Q[t][1]) + my)
                    cy0, cx0 = max(0, min(cy0, cy1)), max(0, min(cx0, cx1)); cy1, cx1 = min(gr.H, max(cy1, cy0) + 1), min(gr.W, cx1 + 1)
                    ok = [((gr.full[L][cy0:cy1, cx0:cx1] == 0) | (gr.full[L][cy0:cy1, cx0:cx1] == kk)).tolist() for L in range(nl)]
                    vok = np.zeros((cy1 - cy0, cx1 - cx0), bool).tolist()   # no vias in a stub
                    loc = lambda cs: {(L, y - cy0, x - cx0) for L, y, x in cs if cy0 <= y < cy1 and cx0 <= x < cx1}
                    path = astar(ok, vok, nl, loc(st), loc(gl))
                    if not path:
                        good, why = False, "no stub path"; break
                    paths.append(path)
                    pw.append((n, pad, (cy0, cx0), path))
                    # paint the stub so the next stub keeps clear of it (as a different net)
                    R = max(1, int((1.0) * (w + clr) / gr.g))
                    for (L, y, x) in path:
                        sl = (slice(max(0, y + cy0 - R), y + cy0 + R + 1), slice(max(0, x + cx0 - R), x + cx0 + R + 1))
                        gr.full[L][sl] = np.where(gr.full[L][sl] == 0, -7, gr.full[L][sl])
                for L, a in saved:
                    gr.full[L][:] = a
                if good and len({p[-1][-1][0] for p in pw}) > 1:
                    good, why = False, "stubs on 2 layers"
                if good:
                    # the stand-in pad at P, on the lane layer: must be free of other nets
                    py, px = gr.cell(*P)
                    r = int(W / 2 / gr.g) + 1
                    L0 = paths[0][-1][0]
                    blk = gr.full[L0][max(0, py - r):py + r + 1, max(0, px - r):px + r + 1]
                    if blk.size == 0 or (blk != 0).any():
                        good, why = False, "S pad blocked"
                if good:
                    endres[e] = mouth; done = True
                    segs_e = []
                    for t, (n, pad, (oy, ox), path) in enumerate(pw):
                        pts = [(gr.x0 + (x + ox) * gr.g, gr.y0 + (y + oy) * gr.g) for (_, y, x) in path]
                        pts = [(pins[t][0], pins[t][1])] + pts + [Q[t]]
                        # drop collinear points
                        simp = [pts[0]]
                        for a_, b_ in zip(pts[1:-1], pts[2:]):
                            p0 = simp[-1]
                            if abs((a_[0]-p0[0])*(b_[1]-a_[1]) - (a_[1]-p0[1])*(b_[0]-a_[0])) > 1e-6:
                                simp.append(a_)
                        simp.append(pts[-1])
                        for u_, v_ in zip(simp, simp[1:]):
                            if math.hypot(u_[0]-v_[0], u_[1]-v_[1]) > 1e-4:
                                segs_e.append((n, u_, v_, pw[0][3][-1][0]))
                    endres[e + "_d"] = (Q, P, segs_e, pw[0][3][-1][0])
                    break
            if not done:
                break
        if "a_d" in endres and "b_d" in endres and KEEP is not None and i not in KEEP:
            row["why"] = "pruned"
        elif "a_d" in endres and "b_d" in endres:
            row["ok"] = True
            row["mouth"] = {"a": endres["a"], "b": endres["b"]}
            Qa, Pa, sga, LA = endres["a_d"]; Qb, Pb, sgb, LB = endres["b_d"]
            plan.append({"i": len(plan), "bidx": i, "nets": nets, "S": "E264_S%d" % len(plan), "w": w, "pl": pl, "W": W,
                         "off": [off[t] for t in range(k)], "pins_a": pa, "pins_b": pb, "Qa": Qa, "Qb": Qb, "Pa": Pa,
                         "Pb": Pb, "LA": LA, "LB": LB, "stubs": [list(x) for x in sga + sgb],
                         "pad_pos": {n: [list(ends[n][0]), list(ends[n][1])] for n in nets}})
        else:
            row["why"] = why or "stub blocked"
    od.mkdir(parents=True, exist_ok=True)
    (od / "stubs.json").write_text(json.dumps(rows))
    if plan:
        bn = set(plan[0]["nets"])
        write_board(d, od, plan, name, cur, bn | set(ripped))
    tot = sum(r["D"] for r in rows)
    cov = sum(r["D"] for r in rows if r["ok"])
    why = {}
    for r in rows:
        if not r["ok"]:
            why[r["why"]] = why.get(r["why"], 0) + 1
    print(json.dumps({"board": tag, "bundles": len(rows), "ok": sum(r["ok"] for r in rows), "D_total": round(tot, 1),
                      "D_ok": round(cov, 1), "why": rows[bidx]["why"], "ok1": bool(plan), "order": {o: sum(1 for r in rows if r.get("order") == o and r["ok"]) for o in ("same", "mirrored", "twist")}}))


if __name__ == "__main__":
    main(sys.argv[1])
