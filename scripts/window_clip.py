"""E387 step 1: re-route one window as a stand-alone small Freerouting board.
/usr/bin/python3 scripts/window_clip.py run <short> [--n 3]  -> runs/builder/e387/<short>.json ; table -> s1.md
Clipped board = base board with the window's copper lifted (E385 cut), then everything clipped to window+2 mm:
pads/vias/tracks outside removed, outline = that box, zones/graphics dropped; a lifted-net wire cut by the box gets a
1-pin pad of its width on its layer at the cut (fixed pin). DSN export + same rule patches as section_route3.make_dsn.
Freerouting routes the lifted nets only; new copper is pasted back into the full board (lifted copper removed first).
"""
import json, math, os, re, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import section_route3 as R3  # noqa: E402  (chdir root, imports)
import pcbnew  # noqa: E402
import e139_relay as R  # noqa: E402
import section_score as S  # noqa: E402
from eval import kicad_py, sexpr  # noqa: E402
from eval.baselines import freerouting as base  # noqa: E402
from router.bundle_finish import finish as F  # noqa: E402
from router.fr_keepout import keepout, rules  # noqa: E402
from router import copper_normalize as CN  # noqa: E402

E391 = os.environ.get("E391", "")   # "keep" = cut nets keep strip copper, zones kept; "ident" = same, nothing lifted
OWN = os.environ.get("E401OWN") == "1"   # E401 s3: lifted nets' own copper outside B (within C) is carried as fixed
ARM = "obst" if E391 else os.environ.get("E390", "")   # "" = current arm, "obst" = strip copper kept as fixed obstacles
A, OUT, mm, inside = R3.A, Path("runs/builder/e401/lift" if os.environ.get("E401") else "runs/builder/e391s2/" + E391 if E391 else "runs/builder/e390/" + (ARM or "cur") if os.environ.get("E390") is not None else "runs/builder/e387"), pcbnew.FromMM, R3.inside
PINS = []
NORM = {}
BAND = 2.0
OUTSET = 1.5   # outline sits this far outside the cut box so crossing pins clear the edge keepout


def tmm(v):
    return pcbnew.ToMM(v)


def on_edge(x, y, B, tol=0.01):
    ins = B[0] - tol <= x <= B[2] + tol and B[1] - tol <= y <= B[3] + tol
    return ins and (min(abs(x - B[0]), abs(x - B[2]), abs(y - B[1]), abs(y - B[3])) <= tol)


def clipped_board(lifted, dst, nets, B):
    """Write the clipped board; returns number of crossing pins."""
    C = [B[0] - OUTSET, B[1] - OUTSET, B[2] + OUTSET, B[3] + OUTSET] if (ARM == "obst" or OWN) else B
    b = pcbnew.LoadBoard(str(lifted))
    bx = (lambda t: C) if (E391 or OWN) else (lambda t: C if t.GetNetname() not in nets else B)
    comp = CN.components(b) if E391 else {}
    todo = []
    for fp in b.GetFootprints():
        outs, n_all = [], 0
        for pd in fp.Pads():
            n_all += 1
            q = pd.GetPosition()
            if not inside(tmm(q.x), tmm(q.y), C):
                outs.append(pd)
        todo.append((fp, outs, n_all))
    for fp, outs, n_all in todo:
        if len(outs) == n_all:
            b.RemoveNative(fp)
        else:
            for pd in outs:
                fp.Remove(pd)
    for z in list(b.Zones()):
        if not E391:
            b.RemoveNative(z)
    for d in list(b.GetDrawings()):
        b.RemoveNative(d)
    pins = {}
    for t in list(b.GetTracks()):
        cls = t.GetClass()
        uid = t.m_Uuid.AsString()
        if cls == "PCB_VIA":
            p = t.GetPosition()
            if not inside(tmm(p.x), tmm(p.y), bx(t)):
                b.RemoveNative(t)
        elif cls == "PCB_ARC":
            if not all(inside(tmm(p.x), tmm(p.y), bx(t)) for p in (t.GetStart(), t.GetMid(), t.GetEnd())):
                b.RemoveNative(t)
        else:
            s, e = t.GetStart(), t.GetEnd()
            seg = (tmm(s.x), tmm(s.y), tmm(e.x), tmm(e.y), 0, 0)
            c = S.clip(seg, *(bx(t)))
            if c is None or math.hypot(c[2] - c[0], c[3] - c[1]) < 1e-4:
                if t.GetNetname() in nets:   # stub of a lifted net ending on the box edge: its end is a fixed terminal
                    for k in (0, 1):
                        x, y = seg[2 * k], seg[2 * k + 1]
                        if on_edge(x, y, C if (E391 or OWN) else B):
                            pins.setdefault((t.GetNetname(), t.GetLayer(), round(x, 2), round(y, 2)), (x, y, t.GetWidth(), t.GetNet(), comp.get(uid, -1), t.GetLayer()))
                b.RemoveNative(t)
                continue
            for k, (x, y) in enumerate(((c[0], c[1]), (c[2], c[3]))):
                ox, oy = seg[2 * k], seg[2 * k + 1]
                if math.hypot(x - ox, y - oy) > 1e-4 and t.GetNetname() in nets:
                    pins.setdefault((t.GetNetname(), t.GetLayer(), round(x, 2), round(y, 2)), (x, y, t.GetWidth(), t.GetNet(), comp.get(uid, -1), t.GetLayer()))
            t.SetStart(pcbnew.VECTOR2I(mm(c[0]), mm(c[1]))); t.SetEnd(pcbnew.VECTOR2I(mm(c[2]), mm(c[3])))
    PINS[:] = [(x, y) for (x, y, w, net, cp, ly) in pins.values()]
    groups = {}
    for (nn, lay, _, _), (x, y, w, net, cp, ly) in pins.items():
        groups.setdefault((nn, cp), []).append((x, y, lay, w, net))
    linked = {k: v for k, v in groups.items() if len(v) > 1 and k[1] != -1} if E391 and os.environ.get('E391L', '1') == '1' else {}
    gl = {}
    for k, v in linked.items():
        for (x, y, lay, w, net) in v:
            gl.setdefault((k[0], round(x, 2), round(y, 2)), set()).update(l for (_, _, l, _, _) in v)
    for i, ((nn, lay, _, _), (x, y, w, net, cp, ly)) in enumerate(pins.items()):
        fp = pcbnew.FOOTPRINT(b)
        fp.SetFPID(pcbnew.LIB_ID("clip", f"XP{i}"))
        fp.SetReference(f"XP{i}")
        pd = pcbnew.PAD(fp)
        pd.SetShape(pcbnew.PAD_SHAPE_CIRCLE); pd.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
        pd.SetSize(pcbnew.VECTOR2I(w, w)); ls = pcbnew.LSET(); [ls.AddLayer(l) for l in (gl.get((nn, round(x, 2), round(y, 2))) or {lay})]; pd.SetLayerSet(ls); pd.SetNumber("1")
        pd.SetNet(net)
        fp.Add(pd)
        fp.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y))); pd.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        b.Add(fp)
    nl = 0
    for gi, (k, v) in enumerate(sorted(linked.items(), key=lambda kv: kv[0][0] + str(kv[0][1]))):
        d = 0.6 * (gi + 1)
        for a, c in zip(v, v[1:]):
            nl += CN.add_wire(b, CN.ring_path(C, (a[0], a[1]), (c[0], c[1]), d), v[0][2], v[0][3], v[0][4].GetNetCode())
    if E391:
        NORM.update(CN.normalize(b)); NORM['links'] = nl; NORM['groups'] = len(linked)
    r = pcbnew.PCB_SHAPE(b)
    r.SetShape(pcbnew.SHAPE_T_RECT); r.SetLayer(pcbnew.Edge_Cuts); r.SetWidth(mm(0.1))
    ex = OUTSET + (0.6 * (len(linked) + 1) + 0.6 if linked else 0)
    r.SetStart(pcbnew.VECTOR2I(mm(B[0] - ex), mm(B[1] - ex))); r.SetEnd(pcbnew.VECTOR2I(mm(B[2] + ex), mm(B[3] + ex)))
    b.Add(r)
    pcbnew.SaveBoard(str(dst), b)
    F._sidecars(lifted, dst)
    return len(pins)


def clip_dsn(cb, work, routed):
    tree = sexpr.parse_file(cb)
    minima = keepout.board_minima(Path(cb).with_suffix(".kicad_pro"))
    dsn = work / "c.dsn"
    kicad_py.run("export-dsn", cb, dsn)
    text, _ = keepout.strip_permissive_keepouts(dsn.read_text(), keepout.permissive_zone_polygons(tree))
    text, _ = keepout.power_layers_to_signal(text)
    text = text if os.environ.get("E391R") else text.replace("(type route)", "(type protect)")
    if os.environ.get("E391R") == "2":
        text = text.replace("(type protect)", "(type route)")
    text = keepout.clamp_dsn(keepout.patch_dsn(text, keepout.netless_items(tree)), minima)
    text = keepout.inflate_edge_keepouts(text, minima.get("min_copper_edge_clearance", 0))[0]
    text = rules.apply_board_rules(text, tree, minima)[0]
    text = re.sub(r'"([^"\n()]*/)"(\w+)""', r'"\1_\2_"', text)
    text, _ = R.keep_nets(text, set(routed))
    if os.environ.get('E389SNAP', '1') == '1':
        from router.fr_keepout.snap_ends import snap_dsn
        text, _snap = snap_dsn(text, float(os.environ.get('E389TOL', '10')))
    dsn.write_text(text)
    return dsn, minima


def marks(r):
    out = []
    for v in r.get("violations") or []:
        its = v.get("items") or []
        if its and its[0].get("pos"):
            out.append((v["type"], round(its[0]["pos"]["x"], 1), round(its[0]["pos"]["y"], 1), [(i["pos"]["x"], i["pos"]["y"]) for i in its if i.get("pos")]))
    return out


def classify(dd, bd, B, pins):
    """new marks (type+pos not in base) by place: pin (<0.3 mm of a boundary pin) / box / strip / outside."""
    old = {(t, x, y) for t, x, y, _ in marks(bd)}
    res = {"pin": 0, "box": 0, "strip": 0, "outside": 0}
    for t, x, y, ps in marks(dd):
        if (t, x, y) in old:
            continue
        if any(math.hypot(px - qx, py - qy) < 0.3 for px, py in ps for qx, qy in pins):
            res["pin"] += 1
        elif inside(x, y, B):
            res["box"] += 1
        elif inside(x, y, [B[0] - OUTSET, B[1] - OUTSET, B[2] + OUTSET, B[3] + OUTSET]):
            res["strip"] += 1
        else:
            res["outside"] += 1
    return res


def key(t):
    a, c = t.GetStart(), t.GetEnd()
    return (t.GetNetname(), t.GetLayer(), *sorted([(a.x // 3000, a.y // 3000), (c.x // 3000, c.y // 3000)]))


def load(p):
    import gc
    for _ in range(4):
        b = pcbnew.LoadBoard(str(p))
        if hasattr(b, "GetTracks"):
            return b
        gc.collect()
    raise RuntimeError("LoadBoard gave a broken object for " + str(p))


def paste(full_lifted, clipped, imp, nets, dst, B):
    Cb = [B[0] - OUTSET, B[1] - OUTSET, B[2] + OUTSET, B[3] + OUTSET] if B else None
    ok = (lambda p: True) if not Cb else (lambda p: Cb[0] - 0.01 <= tmm(p.x) <= Cb[2] + 0.01 and Cb[1] - 0.01 <= tmm(p.y) <= Cb[3] + 0.01)
    """new copper of `nets` in imp (not in clipped) -> full_lifted."""
    b = load(full_lifted)
    cb = load(clipped)
    ib = load(imp)
    have = {key(t) for t in cb.GetTracks() if t.GetClass() == "PCB_TRACK"}
    hv = {(t.GetNetname(), t.GetPosition().x // 150000, t.GetPosition().y // 150000) for t in cb.GetTracks() if t.GetClass() == "PCB_VIA"}
    n = 0
    for t in ib.GetTracks():
        nn = t.GetNetname()
        net = b.FindNet(nn)
        if nn not in nets or net is None or not (ok(t.GetStart()) and ok(t.GetEnd())):
            continue
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            if any((nn, p.x // 150000 + i, p.y // 150000 + j) in hv for i in (-1, 0, 1) for j in (-1, 0, 1)):
                continue
            v = pcbnew.PCB_VIA(b)
            v.SetPosition(p); v.SetViaType(t.GetViaType()); v.SetLayerPair(t.TopLayer(), t.BottomLayer())
            v.SetWidth(t.GetWidth()); v.SetDrill(t.GetDrill()); v.SetNet(net)
            b.Add(v); n += 1
        elif t.GetClass() == "PCB_TRACK" and key(t) not in have:
            v = pcbnew.PCB_TRACK(b)
            v.SetStart(t.GetStart()); v.SetEnd(t.GetEnd()); v.SetLayer(t.GetLayer()); v.SetWidth(t.GetWidth()); v.SetNet(net)
            b.Add(v); n += 1
    pcbnew.SaveBoard(str(dst), b)
    F._sidecars(full_lifted, dst)
    return n


def fr(dsn, work, fr_s):
    work = work.resolve()
    dsn = dsn.resolve()
    ses = work / "c.ses"
    if ses.exists():
        ses.unlink()
    cmd = [str(base.FREEROUTING), "-de", str(dsn), "-do", str(ses), "-mt", "1",
           f"--router.job_timeout={base._hms(fr_s)}", "--router.fanout.enabled=false"]
    with open(work / "fr.log", "w") as lf:
        try:
            subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, timeout=fr_s + 20, cwd=work)
        except subprocess.TimeoutExpired:
            return None, "killed"
    m = re.search(r"for (\d+) unrouted", (work / "fr.log").read_text())
    return ses, (int(m.group(1)) if m else -1)


def run_board(short, n, only=None):
    if only is None:   # one fresh process per window: pcbnew board proxies go stale after several loads
        for wi in range(n):
            ed = OUT / "err"; ed.mkdir(parents=True, exist_ok=True)
            with open(ed / f"{short}_w{wi}.err", "w") as ef:
                subprocess.run(["/usr/bin/python3", __file__, "run", short, "--only", str(wi)], stdout=subprocess.DEVNULL, stderr=ef)
            f = OUT / f"{short}_w{wi}.json"
            print(json.dumps(json.load(open(f))[0]) if f.exists() else f"{short} w{wi} FAILED", flush=True)
        return
    name, rd, d, bundles, clear, wins = R3.prep(short)
    inp = rd / "input.kicad_pcb"
    W = R3.OUT / "s4work" / short
    base_b = W / "base.kicad_pcb"
    bd = F.drc(base_b)
    bk, bopen = F.vkeys(bd), R3.open_by_net(bd)
    bb = pcbnew.LoadBoard(str(base_b))
    zn = {z.GetNetname() for z in bb.Zones() if not z.GetIsRuleArea()}
    sdd, sb = S.Side(d, clear), S.Side(A.parse_board(base_b), clear)
    rows = []
    OUT.mkdir(parents=True, exist_ok=True)
    for wi, win in enumerate(wins[:n]):
        if wi != only:
            continue
        wb = R3.shrink_box(bb, win)
        B = [wb[0] - BAND, wb[1] - BAND, wb[2] + BAND, wb[3] + BAND]
        w = OUT / "work" / short / f"w{wi}"
        w.mkdir(parents=True, exist_ok=True)
        t0 = time.monotonic()
        lifted, cbp, outp = w / "lifted.kicad_pcb", w / "clip.kicad_pcb", w / "out.kicad_pcb"
        nets = R3.cut(base_b, lifted, B)["nets"]   # step 2: lift the whole clip box
        if E391 == "ident":   # lift nothing: clip the unlifted base board, nets still the window's
            import shutil
            lifted0 = lifted
            lifted = w / "ident.kicad_pcb"
            shutil.copy(base_b, lifted); F._sidecars(base_b, lifted)
        routed = nets - zn
        ld = R3.open_by_net(F.drc(lifted0 if E391 == "ident" else lifted))
        lifted_conn = sum(v - bopen.get(k, 0) for k, v in ld.items() if k in routed and v > bopen.get(k, 0))
        row = {"board": short, "win": win, "nets": len(nets), "lifted_conn": lifted_conn}
        o0, s0 = R3.sec(sdd, sb, bundles, win, 0)
        row["pins"] = clipped_board(lifted, cbp, nets, B)
        row["norm"] = dict(NORM)
        row["clip_open"] = sum(R3.open_by_net(F.drc(cbp)).values())
        dsn, minima = clip_dsn(cbp, w, routed)
        ses, cnt = fr(dsn, w, int(max(15, min(30, 6 + 4 * len(nets)))))
        row["start"] = cnt
        if ses and ses.exists() and ses.stat().st_size > 0:
            txt, _ = keepout.clamp_ses(ses.read_text(), minima["min_track_width"])
            txt, _ = keepout.widen_ses_to_class(txt, dsn.read_text())
            ses.write_text(txt)
            imp = w / "imp.kicad_pcb"
            kicad_py.run("import-ses", cbp, ses, imp)
            F._sidecars(cbp, imp)
            json.dump(sorted(routed), open(w / "routed.json", "w"))
            subprocess.run(["/usr/bin/python3", __file__, "paste", str(lifted), str(cbp), str(imp), str(w / "routed.json"), str(outp), json.dumps(B)],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            row["pasted"] = 1
            if zn & nets:
                R3.merge(outp, base_b, zn & nets, outp, wb)
            subprocess.run(["/usr/bin/python3", __file__, "refill", str(outp)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            dd = F.drc(outp)
            op = R3.open_by_net(dd)
            newop = sum(v - bopen.get(k, 0) for k, v in op.items() if v > bopen.get(k, 0))
            row["left_open"] = newop
            nd = F.vdelta(F.vkeys(dd), bk)
            row["dangling"] = nd.pop("track_dangling|Track", 0)   # E401: loose stubs counted apart, not a new error
            row["new_drc"] = nd
            row["where"] = classify(dd, bd, B, list(PINS))
            row["whole"] = newop == 0
            o1, s1 = R3.sec(sdd, S.Side(A.parse_board(outp), clear), bundles, win, newop)
            row.update(vias=[o0["vias"], o1["vias"]], sbs=[o0["sbs_mm"], o1["sbs_mm"]], score=[s0, s1])
        else:
            row["error"] = "no session"
        row["secs"] = round(time.monotonic() - t0, 1)
        rows.append(row)
        print(json.dumps({k: row.get(k) for k in ("board", "lifted_conn", "start", "whole", "left_open", "secs")}), flush=True)
        json.dump(rows, open(OUT / f"{short}_w{wi}.json", "w"), indent=1)


def table():
    rows = []
    for s in R3.BOARDS:
        for wi in range(3):
            p = OUT / f"{s}_w{wi}.json"
            if p.exists():
                rows += json.load(open(p))
    L = ["| board | window | lifted conn | FR start | pins | whole | left open | new DRC | vias b->a | sbs mm b->a | score b->a | s |", "|---|" * 0 + "---|" * 12]
    m = g = 0
    for r in rows:
        ok_c = r.get("start") == r["lifted_conn"]
        ok_w = bool(r.get("whole")) and not r.get("new_drc") and r.get("secs", 99) < 60
        m += ok_c; g += ok_w
        L.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            r["board"], [round(v) for v in r["win"][:2]], r["lifted_conn"], r.get("start"), r.get("pins"),
            "y" if r.get("whole") else "n", r.get("left_open", "-"), json.dumps(r.get("new_drc", "-")),
            "->".join(map(str, r.get("vias", ["-"]))), "->".join(map(str, r.get("sbs", ["-"]))),
            "->".join(map(str, r.get("score", ["-"]))), r.get("secs")))
    L.append(f"\nStart count matches: {m} of {len(rows)} (bar 11). Whole, no new DRC, <60 s: {g} of {len(rows)} (bar 8).")
    (OUT / "s2.md").write_text("\n".join(L) + "\n")
    print(L[-1])


if __name__ == "__main__":
    if sys.argv[1] == "refill":
        F.refill(sys.argv[2])
    elif sys.argv[1] == "paste":
        paste(sys.argv[2], sys.argv[3], sys.argv[4], set(json.load(open(sys.argv[5]))), sys.argv[6], json.loads(sys.argv[7]) if len(sys.argv) > 7 else None)
    elif sys.argv[1] == "table":
        table()
    else:
        run_board(sys.argv[2], int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 3,
                  int(sys.argv[sys.argv.index("--only") + 1]) if "--only" in sys.argv else None)
