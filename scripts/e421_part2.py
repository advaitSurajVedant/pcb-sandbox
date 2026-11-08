BIDS = set()


def lay_relaxed(Fn, o):
    """search with the named blockers' cells passable (cost PEN each); returns res or None"""
    k = Fn.idx[o["net"]]
    pa = Fn.A._pad_at(Fn.pads_of.get(k, ()), *o["a"]); pb = Fn.A._pad_at(Fn.pads_of.get(k, ()), *o["b"])
    wd = round(max(o["width"], MINW), 4); gr = Fn.grid(wd)
    sa, sb = Fn._cells(gr, pa, k), Fn._cells(gr, pb, k)
    bi = [Fn.idx[n] for n in BIDS if n in Fn.idx]
    xs = [BOX[0], BOX[2]]; ys = [BOX[1], BOX[3]]
    cy0, cx0 = gr.cell(min(xs), min(ys)); cy1, cx1 = gr.cell(max(xs), max(ys))
    cy0, cy1, cx0, cx1 = min(cy0, cy1), max(cy0, cy1) + 1, min(cx0, cx1), max(cx0, cx1) + 1
    ok, cost = [], []
    for L in range(Fn.nl):
        f = gr.full[L][cy0:cy1, cx0:cx1]
        isb = np.isin(f, bi)
        ok.append(((f == 0) | (f == k) | isb).tolist()); cost.append((isb * PEN).astype(float).tolist())
    vok = ((gr.vfull[cy0:cy1, cx0:cx1] == 0) | (gr.vfull[cy0:cy1, cx0:cx1] == k)).tolist()
    loc = lambda cs: {(L, y - cy0, x - cx0) for L, y, x in cs if cy0 <= y < cy1 and cx0 <= x < cx1}
    st, gl = loc(sa), loc(sb)
    if not st or not gl:
        return None
    path = astar_soft(cost, ok, vok, Fn.nl, st, gl, MF.VIA_COST)
    return Fn._convert(gr, path, cy0, cx0, pa, pb, wd) if path else None


def closest(p, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy or 1e-9)))
    return (ax + t * dx, ay + t * dy)


def samples(a, b, step=0.1):
    n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]


def plan_shoves(Fn, stage, res, bset):
    """blocking segments of the relaxed path: list of dict(track idx, shift needed, room, normal)"""
    bd = pcbnew.LoadBoard(str(stage)); names = list(Fn.b["layers"]); clr = Fn.rules["clearance"]; w = res["w"]
    gr = Fn.grid(w); out = []; vias = 0; cross = 0
    psamp = [(L, p) for L, ax, ay, bx, by in res["segs"] for p in samples((ax, ay), (bx, by))]
    for i, t in enumerate(bd.GetTracks()):
        if t.GetNetname() not in bset:
            continue
        if t.GetClass() == "PCB_VIA":
            c = t.GetPosition(); req = w / 2 + clr + pcbnew.ToMM(t.GetWidth()) / 2
            if any(math.hypot(p[0] - c.x / MM, p[1] - c.y / MM) < req - 0.005 for L, p in psamp):
                vias += 1
            continue
        try:
            L = names.index(bd.GetLayerName(t.GetLayer()))
        except ValueError:
            continue
        s, e = t.GetStart(), t.GetEnd(); a = (s.x / MM, s.y / MM); b = (e.x / MM, e.y / MM)
        tw = pcbnew.ToMM(t.GetWidth()); req = w / 2 + clr + tw / 2
        best = None
        for l2, p in psamp:
            if l2 != L:
                continue
            q = closest(p, a, b); d = math.hypot(q[0] - p[0], q[1] - p[1])
            if best is None or d < best[0]:
                best = (d, p, q)
        if best is None or best[0] >= req - 0.005:
            continue
        d, p, q = best
        if d < 0.02:
            cross += 1; out.append(dict(i=i, net=t.GetNetname(), crossing=True)); continue
        nx, ny = (q[0] - p[0]) / d, (q[1] - p[1]) / d
        need = req - d + 0.03
        room = 0.0
        for step in range(0, 21):
            sh = step * 0.05; ok = True
            for x, y in samples((a[0] + nx * sh, a[1] + ny * sh), (b[0] + nx * sh, b[1] + ny * sh), 0.2):
                cy, cx = gr.cell(x, y)
                if not (0 <= cy < gr.H and 0 <= cx < gr.W) or gr.full[L][cy, cx] not in (0, Fn.idx.get(t.GetNetname())):
                    ok = False; break
            if not ok:
                break
            room = sh
        out.append(dict(i=i, net=t.GetNetname(), layer=L, need=round(need, 3), room=round(room, 2), n=(nx, ny), a=a, b=b))
    return out, vias, cross


def apply_shoves(stage, dst, plan, extra=0.0):
    bd = pcbnew.LoadBoard(str(stage)); trk = list(bd.GetTracks()); n = 0
    for sp in plan:
        if sp.get("crossing"):
            continue
        t = trk[sp["i"]]; d = sp["need"] + extra; nx, ny = sp["n"]
        a, b = sp["a"], sp["b"]; a2 = (a[0] + nx * d, a[1] + ny * d); b2 = (b[0] + nx * d, b[1] + ny * d)
        net, lay, wn = t.GetNet(), t.GetLayer(), t.GetWidth()
        bd.RemoveNative(t)
        for p, q in ((a, a2), (a2, b2), (b2, b)):
            s = pcbnew.PCB_TRACK(bd); s.SetStart(pcbnew.VECTOR2I(int(p[0] * MM), int(p[1] * MM)))
            s.SetEnd(pcbnew.VECTOR2I(int(q[0] * MM), int(q[1] * MM))); s.SetWidth(wn); s.SetLayer(lay); s.SetNet(net)
            bd.Add(s)
        n += 1
    pcbnew.SaveBoard(str(dst), bd); F._sidecars(BASE, dst)
    return n


ids = {nm: int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "([^"]*)"\)', BASE.read_text(), re.M)}
dd0 = F.drc(BASE); bk = F.vkeys(dd0); KM0 = sum(R3.open_by_net(dd0).values())


def opens(b):
    return A.autopsy(str(b), str(inp))["list"]


def count(lst):
    c = {}
    for o in lst:
        c[o["net"]] = c.get(o["net"], 0) + 1
    return c


def drc(b):
    dd = F.drc(b); nd = F.vdelta(F.vkeys(dd), bk); nd.pop("track_dangling|Track", 0)
    return nd, sum(R3.open_by_net(dd).values())


NET = sys.argv[2]; CAP = float(sys.argv[3]) if len(sys.argv) > 3 else 300
t0 = time.time()
o0 = max([o for o in AUT["list"] if o["net"] == NET and o["class"] == "wires"], key=lambda o: o["length"])
cnt0 = count(opens(BASE)); now = [o for o in opens(BASE) if o["net"] == NET]
o = max(now, key=lambda o: o["length"]); line = (o["a"], o["b"])
BOX[:] = [min(line[0][0], line[1][0]) - MARGIN, min(line[0][1], line[1][1]) - MARGIN, max(line[0][0], line[1][0]) + MARGIN, max(line[0][1], line[1][1]) + MARGIN]
BIDS.update(o0.get("blockers", [])[:8])
if not BIDS:
    bd = pcbnew.LoadBoard(str(BASE))
    BIDS.update({t.GetNetname() for t in bd.GetTracks() if t.GetNetname() and t.GetNetname() != NET and near(t, line[0], line[1], 3.0)})
row = dict(board=SHORT, net=NET, route_s=ROUTE_S, blockers=sorted(BIDS), rounds=[], closed=False)
stage = BASE
for rd in range(3):
    if time.time() - t0 > CAP:
        row["note"] = "time cap"; break
    Fn = Fin(str(stage), str(inp)); Fn.cost_segs = None
    res = lay_relaxed(Fn, o)
    if not res:
        row["rounds"].append(dict(note="no relaxed path")); break
    plan, nv, nc = plan_shoves(Fn, stage, res, BIDS)
    r = dict(relaxed_vias=len(res["vias"]), blocking=[{k: v for k, v in p.items() if k in ("net", "need", "room", "crossing", "layer")} for p in plan], via_blockers=nv, crossings=nc)
    row["rounds"].append(r)
    if not plan or all(p.get("crossing") for p in plan):
        r["note"] = "nothing shovable" if plan or nv else "relaxed path has no blocker"; break
    for extra in (0.0, 0.1):
        dst = D / ("s_%s_%d_%d.kicad_pcb" % (NET[:12].replace("/", "_"), rd, int(extra * 10)))
        r["shoved"] = apply_shoves(stage, dst, plan, extra)
        Fn2 = Fin(str(dst), str(inp)); Fn2.cost_segs = None
        res2 = Fn2.lay(o)
        if not res2:
            r.setdefault("lay_fail_extra", []).append(extra); continue
        out = D / ("l_%s_%d_%d.kicad_pcb" % (NET[:12].replace("/", "_"), rd, int(extra * 10)))
        ls, _ = MF.lines_for(Fn2, ids, NET, res2); MF.write(dst, out, [ls]); F._sidecars(BASE, out); F.refill(out)
        nd, km = drc(out); nowc = count(opens(out))
        lost = {k: v - cnt0.get(k, 0) for k, v in nowc.items() if k != NET and v > cnt0.get(k, 0)}
        r.update(extra=extra, new_drc=nd, kicad_missing=km, lost=lost, net_open=nowc.get(NET, 0))
        if not nd and not lost and km <= KM0 and nowc.get(NET, 0) < cnt0.get(NET, 0):
            row["closed"] = True
        break
    if row["closed"] or "extra" in r:
        break
    stage = dst  # keep the shove, look again
row["wall_s"] = round(time.time() - t0, 1); row["frac_of_route"] = round(row["wall_s"] / ROUTE_S, 4)
json.dump(row, open(D.parent / ("s1_%s.json" % NET.replace("/", "_")), "w"), indent=1, default=str)
print(json.dumps(row, default=str)[:1500])
