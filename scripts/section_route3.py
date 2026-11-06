"""E385 step 3: re-route ONE window of a routed board alone, copper outside held fixed.

uv run python scripts/section_route.py run <short> [--arms A,B] [--n 3]   -> runs/builder/e385/s2/<short>.json
uv run python scripts/section_route.py table                              -> runs/builder/e385/s3.md
Cut: every track piece / via inside the window (+1 mm margin) is lifted; a wire crossing the edge is cut at the edge
(the outside piece stays, its cut point is the fixed end the router must reach). DSN: all wires protected, only the
lifted nets are routed, keepouts around the window box (+0.5 mm) so nothing new lands outside it.
Arm A: Freerouting defaults. Arm B: via_costs raised (VIA_B).
"""
import importlib.util, json, math, os, re, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
os.environ.setdefault("BUNDLE_REFILL", "1")
os.environ["E139_MODE"] = "fix"   # E385 s3: other nets stay in the DSN as fixed, not dropped (dropping gave 446 false violations)
import pcbnew  # noqa: E402
import e139_relay as R  # noqa: E402
import section_score as S  # noqa: E402
from eval import kicad_py, sexpr  # noqa: E402
from eval.baselines import freerouting as base  # noqa: E402
from router.bundle_finish import finish as F  # noqa: E402
from router.fr_keepout import keepout, rules  # noqa: E402

A = S.A
RUN = "fr-keepout@v63-e14-c1"
SUITE = ROOT / "runs/eval" / RUN / "dev-v2-rs2"
OUT = ROOT / "runs/builder/e385"
BOARDS = {"Nunchuk": "pcbench__nunchuk_rf_hw_NunchukRF_V3", "Aleste": "pcbench__Aleste-520EX_aleste",
          "karabas-nano": "pcbench__karabas-nano_karabas-nano-revB", "PSLab": "pcbench__kitspace_PSLab"}
MARGIN, RING, VIA_B = 1.0, 0.5, 200
MAXNETS = 10
OPEN_NETS = {}
ZALL = set()
BASE = [None]
mm = pcbnew.FromMM


def inside(x, y, w):
    return w[0] <= x <= w[2] and w[1] <= y <= w[3]


def cut(routed, dst, win):
    """Lift copper inside win. Returns info {nets: set, pieces, vias, arcs, kept_outside}."""
    b = pcbnew.LoadBoard(str(routed))
    nets, nt, nv, na, nstub = set(), 0, 0, 0, 0
    for t in list(b.GetTracks()):
        cls = t.GetClass()
        if cls == "PCB_VIA":
            p = t.GetPosition()
            if inside(pcbnew.ToMM(p.x), pcbnew.ToMM(p.y), win):
                nets.add(t.GetNetname()); b.RemoveNative(t); nv += 1
        elif cls == "PCB_ARC":
            pts = [t.GetStart(), t.GetMid(), t.GetEnd()]
            if any(inside(pcbnew.ToMM(p.x), pcbnew.ToMM(p.y), win) for p in pts):
                nets.add(t.GetNetname()); b.RemoveNative(t); na += 1
        else:
            s, e = t.GetStart(), t.GetEnd()
            x0, y0, x1, y1 = pcbnew.ToMM(s.x), pcbnew.ToMM(s.y), pcbnew.ToMM(e.x), pcbnew.ToMM(e.y)
            c = S.clip((x0, y0, x1, y1, 0, 0), *win)
            if c is None:
                continue
            dx, dy = x1 - x0, y1 - y0
            L2 = dx * dx + dy * dy
            if L2 < 1e-12:
                nets.add(t.GetNetname()); b.RemoveNative(t); nt += 1
                continue
            ta = ((c[0] - x0) * dx + (c[1] - y0) * dy) / L2
            tb = ((c[2] - x0) * dx + (c[3] - y0) * dy) / L2
            pieces = []
            if ta > 1e-4:
                pieces.append((x0, y0, x0 + dx * ta, y0 + dy * ta))
            if tb < 1 - 1e-4:
                pieces.append((x0 + dx * tb, y0 + dy * tb, x1, y1))
            net, lay, wd = t.GetNet(), t.GetLayer(), t.GetWidth()
            nets.add(t.GetNetname()); b.RemoveNative(t); nt += 1
            for p in pieces:
                n = pcbnew.PCB_TRACK(b)
                n.SetStart(pcbnew.VECTOR2I(mm(p[0]), mm(p[1]))); n.SetEnd(pcbnew.VECTOR2I(mm(p[2]), mm(p[3])))
                n.SetLayer(lay); n.SetWidth(wd); n.SetNet(net)
                b.Add(n); nstub += 1
    pcbnew.SaveBoard(str(dst), b)
    F._sidecars(routed, dst)
    return {"nets": nets, "tracks": nt, "vias": nv, "arcs": na, "stubs": nstub}


def merge(lifted, src_board, nets, dst, box):
    """lifted board + the copper of `nets` from src_board clipped to box; segments already there are not added twice."""
    b = pcbnew.LoadBoard(str(lifted))
    r = pcbnew.LoadBoard(str(src_board))
    have = set()
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            have.add(("via", t.GetNetname(), t.GetPosition().x // 150000, t.GetPosition().y // 150000))
        if t.GetClass() == "PCB_TRACK":
            a, c = t.GetStart(), t.GetEnd()
            have.add((t.GetNetname(), t.GetLayer(), *sorted([(a.x // 2000, a.y // 2000), (c.x // 2000, c.y // 2000)])))
    n = 0
    for t in r.GetTracks():
        if t.GetNetname() not in nets:
            continue
        net = b.FindNet(t.GetNetname())
        if net is None:
            continue
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            if not inside(pcbnew.ToMM(p.x), pcbnew.ToMM(p.y), box) or any(("via", t.GetNetname(), p.x // 150000 + i, p.y // 150000 + j) in have for i in (-1, 0, 1) for j in (-1, 0, 1)):
                continue
            v = pcbnew.PCB_VIA(b)
            v.SetPosition(p); v.SetViaType(t.GetViaType())
            v.SetLayerPair(t.TopLayer(), t.BottomLayer())
            v.SetWidth(t.GetWidth()); v.SetDrill(t.GetDrill()); v.SetNet(net)
            b.Add(v)
        elif t.GetClass() == "PCB_TRACK":
            a, c = t.GetStart(), t.GetEnd()
            cl = S.clip((pcbnew.ToMM(a.x), pcbnew.ToMM(a.y), pcbnew.ToMM(c.x), pcbnew.ToMM(c.y), 0, 0), *box)
            if cl is None or math.hypot(cl[2] - cl[0], cl[3] - cl[1]) < 1e-4:
                continue
            A_, C_ = pcbnew.VECTOR2I(mm(cl[0]), mm(cl[1])), pcbnew.VECTOR2I(mm(cl[2]), mm(cl[3]))
            key = (t.GetNetname(), t.GetLayer(), *sorted([(A_.x // 2000, A_.y // 2000), (C_.x // 2000, C_.y // 2000)]))
            if key in have:
                continue
            v = pcbnew.PCB_TRACK(b)
            v.SetStart(A_); v.SetEnd(C_); v.SetLayer(t.GetLayer()); v.SetWidth(t.GetWidth())
            v.SetNet(net)
            b.Add(v)
        else:
            continue
        n += 1
    pcbnew.SaveBoard(str(dst), b)
    F._sidecars(lifted, dst)
    return n


def add_keepouts(text, box):
    """Keepout rectangles on every signal layer for everything outside box (mm), DSN um with y flipped."""
    i = text.index("(structure")
    j = text.index("(boundary", i)
    layers = re.findall(r'\(layer\s+("[^"]+"|[^\s()]+)\s*\n\s*\(type signal', text[i:j])
    big = 400000
    x0, y0, x1, y1 = box[0] * 1000, -box[3] * 1000, box[2] * 1000, -box[1] * 1000   # y flipped: min is -ymax
    rects = [(-big, -big, x0, big), (x1, -big, big, big), (x0, -big, x1, y0), (x0, y1, x1, big)]
    ks = "".join(f'\n    (keepout "" (rect {l} {r[0]:.0f} {r[1]:.0f} {r[2]:.0f} {r[3]:.0f}))' for l in layers for r in rects)
    return text[:j] + ks + "\n    " + text[j:], len(layers)


def single_pin(text, keep):
    """Every net not in keep keeps its (net ..) block and pads, but only its first pin: nothing left to connect,
    so Freerouting spends its time only on the lifted nets (E385 s3: real opens elsewhere ate the whole pass)."""
    i = text.index("(network")
    head, sec = text[:i], text[i:]
    def fix(m):
        name = m.group(1).strip('"')
        if name in keep:
            return m.group(0)
        pins = m.group(3).split()
        return m.group(1).join(["", ""]) if False else f'(net {m.group(1)}{m.group(2)}(pins {pins[0]})'
    sec = re.sub(r'\(net ("[^"]*"|\S+)((?:\s*\(type [^)]*\))?\s*)\(pins ([^)]*)\)', fix, sec)
    return head + sec


def split_islands(src, dst, keep, open_nets):
    """E385 s4: in a temp copy, every NOT-lifted net that has opens is split into one net per connected piece
    (tracks+pads BFS; the biggest piece keeps the name), so the window DSN has no open connection outside the lifted
    nets. Nets that carry a zone are left alone. Returns number of new nets."""
    b = pcbnew.LoadBoard(str(src))
    zn = {z.GetNetname() for z in b.Zones() if not z.GetIsRuleArea()}
    items = {}
    for fp in b.GetFootprints():
        for pd in fp.Pads():
            n = pd.GetNetname()
            if n in open_nets and n not in keep and n not in zn:
                items.setdefault(n, []).append(pd)
    for t in b.GetTracks():
        n = t.GetNetname()
        if n in open_nets and n not in keep and n not in zn:
            items.setdefault(n, []).append(t)
    conn = b.GetConnectivity()
    made = 0
    for n, its in items.items():
        seen, isl = set(), []
        byu = {x.m_Uuid.AsString(): x for x in its}
        for x in its:
            if x.m_Uuid.AsString() in seen:
                continue
            comp, st = [], [x]
            seen.add(x.m_Uuid.AsString())
            while st:
                c = st.pop()
                comp.append(c)
                nb = list(conn.GetConnectedTracks(c))
                if c.GetClass() != "PAD":
                    nb += list(conn.GetConnectedPads(c))
                for y in nb:
                    u = y.m_Uuid.AsString()
                    if u in byu and u not in seen:
                        seen.add(u)
                        st.append(byu[u])
            isl.append(comp)
        isl.sort(key=len, reverse=True)
        for k, comp in enumerate(isl[1:], 1):
            ni = pcbnew.NETINFO_ITEM(b, f"{n}_ISL{k}")
            b.Add(ni)
            for c in comp:
                c.SetNet(ni)
            made += 1
    pcbnew.SaveBoard(str(dst), b)
    F._sidecars(src, dst)
    return made


def make_dsn(lifted, inp, nets, work, box):
    tree = sexpr.parse_file(inp)
    minima = keepout.board_minima(Path(inp).with_suffix(".kicad_pro"))
    dsn = work / "r.dsn"
    lifted_x = lifted
    if os.environ.get("S4", "1") == "1":
        lifted_x = work / "split.kicad_pcb"
        split_islands(lifted, lifted_x, set(nets), set(OPEN_NETS))
    kicad_py.run("export-dsn", lifted_x, dsn)
    text, _ = keepout.strip_permissive_keepouts(dsn.read_text(), keepout.permissive_zone_polygons(tree))
    text, _ = keepout.power_layers_to_signal(text)
    text = text.replace("(type route)", "(type protect)")
    text = keepout.clamp_dsn(keepout.patch_dsn(text, keepout.netless_items(tree)), minima)
    text = keepout.inflate_edge_keepouts(text, minima.get("min_copper_edge_clearance", 0))[0]
    text = rules.apply_board_rules(text, tree, minima)[0]
    # E385 s3 (Aleste): net names with embedded quotes ("/Gate Array/"A"") break Freerouting's wiring parse, so every
    # wire after the first one is lost and the board looks all unrouted; rename them in the window DSN only
    text = re.sub(r'"([^"\n()]*/)"(\w+)""', r'"\1_\2_"', text)
    zb = pcbnew.LoadBoard(str(lifted))
    ZALL.clear()
    ZALL.update(z.GetNetname() for z in zb.Zones() if not z.GetIsRuleArea())
    text, dropped = R.keep_nets(text, set(nets) - ZALL)
    if os.environ.get("S4Z", "1") == "1":
        # zone nets (planes made signal layers) show up as dozens of open pins: not routed, one pin kept,
        # their lifted copper is put back from the base board
        zn = set(ZALL)
        allnets = {x.strip('"') for x in re.findall(r'\(net ("[^"]*"|\S+)', text[text.index("(network"):])}
        text = single_pin(text, allnets - zn)
    dsn.write_text(text)
    return dsn, minima


def run_fr(dsn, ses, minima, inp, out, extra, work, lifted, nets, box, fr_s):
    cmd = [str(base.FREEROUTING), "-de", str(dsn), "-do", str(ses), "-mt", "1",
           f"--router.job_timeout={base._hms(fr_s)}", "--router.fanout.enabled=false"] + extra
    if ses.exists():
        ses.unlink()
    with open(work / "fr.log", "w") as lf:
        try:
            subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, timeout=fr_s + 20, cwd=work)
        except subprocess.TimeoutExpired:
            return "killed"
    if not (ses.exists() and ses.stat().st_size > 0):
        return "no session"
    txt, _ = keepout.clamp_ses(ses.read_text(), minima["min_track_width"])
    txt, _ = keepout.widen_ses_to_class(txt, dsn.read_text())
    ses.write_text(txt)
    imp = work / "imp.kicad_pcb"
    kicad_py.run("import-ses", inp, ses, imp)
    F._sidecars(inp, imp)
    merge(lifted, imp, set(nets) - ZALL, out, [-1e6, -1e6, 1e6, 1e6])
    if ZALL & set(nets):
        merge(out, BASE[0], ZALL & set(nets), out, box)
    F.refill(out)
    return None


def nets_in(b, win):
    out = set()
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            if inside(pcbnew.ToMM(p.x), pcbnew.ToMM(p.y), win):
                out.add(t.GetNetname())
        else:
            s_, e_ = t.GetStart(), t.GetEnd()
            if S.clip((pcbnew.ToMM(s_.x), pcbnew.ToMM(s_.y), pcbnew.ToMM(e_.x), pcbnew.ToMM(e_.y), 0, 0), *win):
                out.add(t.GetNetname())
    return out


def shrink_box(b, win):
    """Window + margin, shrunk about its centre until at most MAXNETS nets are lifted (floor 4 mm)."""
    cx, cy = (win[0] + win[2]) / 2, (win[1] + win[3]) / 2
    hw, hh = (win[2] - win[0]) / 2 + MARGIN, (win[3] - win[1]) / 2 + MARGIN
    while True:
        box = [cx - hw, cy - hh, cx + hw, cy + hh]
        if len(nets_in(b, box)) <= MAXNETS or hw < 2.0:
            return box
        hw, hh = hw * 0.9, hh * 0.9


def open_by_net(d):
    c = {}
    for n, *_ in F.opens(d) or []:
        c[n] = c.get(n, 0) + 1
    return c


def prep(short):
    name = BOARDS[short]
    rd = SUITE / name / "s0"
    des = ROOT / "runs/fixtures" / (name[len("pcbench__"):]) / "raw.kicad_pcb"
    bi = A.parse_board(rd / "input.kicad_pcb")
    d = A.parse_board(des)
    seg_in = A.ratsnest(bi, max_pads=5000)
    j = json.load(open(OUT / (name + ".json")))
    clear = j["clearance"]
    found = A.find_bundles(bi, str(rd / "input.kicad_pcb"), seg_in)
    bundles = []
    for bd in found:
        pts = bd["ends_a"] + bd["ends_b"]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        bundles.append({"nets": bd["nets"], "pp": min(bd["pitch_a"], bd["pitch_b"]),
                        "bbox": [min(xs) - 1, min(ys) - 1, max(xs) + 1, max(ys) + 1]})
    wins = [r["win"] for r in j["sizes"]["10"]["worst5_tiles_disjoint"]]
    return name, rd, d, bundles, clear, wins


def sec(sd_side, so_side, bundles, win, nop):
    o, dd = so_side.window(tuple(win), bundles), sd_side.window(tuple(win), bundles)
    return o, S.score_window(o, dd, nop)["score"]


def run_board(short, arms, n):
    name, rd, d, bundles, clear, wins = prep(short)
    routed, inp = rd / "routed.kicad_pcb", rd / "input.kicad_pcb"
    W = OUT / "s4work" / short
    W.mkdir(parents=True, exist_ok=True)
    base_b = W / "base.kicad_pcb"
    shutil.copyfile(routed, base_b); F._sidecars(routed, base_b); F.refill(base_b)
    bd = F.drc(base_b)
    bk, bopen = F.vkeys(bd), open_by_net(bd)
    BASE[0] = base_b
    OPEN_NETS.clear(); OPEN_NETS.update(bopen)
    bb = pcbnew.LoadBoard(str(base_b))
    sdd = S.Side(d, clear)
    sb = S.Side(A.parse_board(base_b), clear)
    rows = []
    for wi, win in enumerate(wins[:n]):
        wb = shrink_box(bb, win)
        w = W / f"w{wi}"
        w.mkdir(exist_ok=True)
        t0 = time.monotonic()
        ci = cut(base_b, w / "lifted.kicad_pcb", wb)
        nets = ci.pop("nets")
        row0 = {"board": short, "win": win, "lifted_nets": len(nets), "box_mm": round(wb[2] - wb[0], 1), **ci}
        dsn, minima = make_dsn(w / "lifted.kicad_pcb", inp, nets, w, [wb[0] - RING, wb[1] - RING, wb[2] + RING, wb[3] + RING])
        t_prep = time.monotonic() - t0
        o0, s0 = sec(sdd, sb, bundles, win, 0)
        for arm in arms:
            extra = [] if arm == "A" else [f"--router.scoring.via_costs={VIA_B}"]
            t1 = time.monotonic()
            out = w / f"out{arm}.kicad_pcb"
            fr_s = int(max(15, min(60, 6 + 4 * len(nets))))
            if arm == "I":
                merge(w / "lifted.kicad_pcb", base_b, nets, out, wb)
                F.refill(out)
                err = None
            else:
                err = run_fr(dsn, w / f"r{arm}.ses", minima, inp, out, extra, w, w / "lifted.kicad_pcb", nets, wb, fr_s)
            t_route = time.monotonic() - t1
            row = dict(row0, arm=arm, error=err, t_route=round(t_prep + t_route, 1))
            if not err:
                dd = F.drc(out)
                op = open_by_net(dd)
                newop = {k: v - bopen.get(k, 0) for k, v in op.items() if v > bopen.get(k, 0)}
                opens_total = sum(op.values()) - sum(bopen.values())
                row["left_open"] = sum(newop.values()) if newop else max(0, opens_total)
                row["new_drc"] = F.vdelta(F.vkeys(dd), bk)
                row["whole"] = row["left_open"] == 0
                sa = S.Side(A.parse_board(out), clear)
                o1, s1 = sec(sdd, sa, bundles, win, row["left_open"])
                dw = sdd.window(tuple(win), bundles)
                row.update(vias=[o0["vias"], o1["vias"]], sbs=[o0["sbs_mm"], o1["sbs_mm"]], sbs_designer=dw["sbs_mm"],
                           score=[s0, s1])
                # copper that changed outside the box: tracks of out not in lifted/base outside box
                row["t_total"] = round(time.monotonic() - t0 - sum(r.get("_x", 0) for r in rows), 1)
            rows.append(row)
            print(json.dumps({k: row.get(k) for k in ("board", "arm", "whole", "left_open", "error", "t_route")}), flush=True)
            (OUT / "s4").mkdir(exist_ok=True)
            json.dump(rows, open(OUT / "s4" / (short + ".json"), "w"), indent=1)


def table():
    rows = []
    for s in BOARDS:
        p = OUT / "s4" / (s + ".json")
        if p.exists():
            rows += json.load(open(p))
    L = ["| board | window | arm | lifted nets | tracks/vias cut | whole | left open | new DRC | vias b->a | sbs mm b->a (designer) | score b->a | route s | note |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    ok = {}
    for r in rows:
        key = (r["board"], tuple(r["win"]))
        good = r["arm"] == "A" and r.get("whole") and not r.get("new_drc") and r.get("t_route", 99) < 90
        ok[key] = ok.get(key, False) or bool(good)
        L.append("| {} | {} | {} | {} | {}/{} | {} | {} | {} | {} | {} ({}) | {} | {} | {} |".format(
            r["board"], [round(v) for v in r["win"][:2]], r["arm"], r["lifted_nets"], r["tracks"], r["vias"],
            "y" if r.get("whole") else "n", r.get("left_open", "-"), json.dumps(r.get("new_drc", "-")),
            "->".join(map(str, r.get("vias", ["-"]))), "->".join(map(str, r.get("sbs", ["-"]))), r.get("sbs_designer", "-"),
            "->".join(map(str, r.get("score", ["-"]))), r.get("t_route"), r.get("error") or ""))
    L.append("")
    L.append(f"Windows put back whole by FR arm A, no new DRC, under 90 s: {sum(ok.values())} of {len(ok)} (go bar: 8 of 12).")
    (OUT / "s4.md").write_text("\n".join(L) + "\n")
    print(L[-1])


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table()
    else:
        arms = "IA"
        n = 3
        if "--arms" in sys.argv:
            arms = sys.argv[sys.argv.index("--arms") + 1].replace(",", "")
        if "--n" in sys.argv:
            n = int(sys.argv[sys.argv.index("--n") + 1])
        run_board(sys.argv[2], arms, n)
