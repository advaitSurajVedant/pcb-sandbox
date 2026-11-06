"""E385 step 2: re-route ONE window of a routed board alone, copper outside held fixed.

uv run python scripts/section_route.py run <short> [--arms A,B] [--n 3]   -> runs/builder/e385/s2/<short>.json
uv run python scripts/section_route.py table                              -> runs/builder/e385/s2.md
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
MARGIN, RING, VIA_B, FR_S = 1.0, 0.5, 200, 40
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


def merge(lifted, routed_ses_board, nets, dst):
    """The SES carries only the routed (kept) nets, so take lifted board + the routed nets' copper from the import."""
    b = pcbnew.LoadBoard(str(lifted))
    r = pcbnew.LoadBoard(str(routed_ses_board))
    for t in list(b.GetTracks()):
        if t.GetNetname() in nets:
            b.RemoveNative(t)
    n = 0
    for t in r.GetTracks():
        if t.GetNetname() not in nets:
            continue
        net = b.FindNet(t.GetNetname())
        if net is None:
            continue
        if t.GetClass() == "PCB_VIA":
            v = pcbnew.PCB_VIA(b)
            v.SetPosition(t.GetPosition()); v.SetViaType(t.GetViaType())
            v.SetLayerPair(t.TopLayer(), t.BottomLayer())
            v.SetWidth(t.GetWidth()); v.SetDrill(t.GetDrill()); v.SetNet(net)
            b.Add(v)
        elif t.GetClass() == "PCB_TRACK":
            v = pcbnew.PCB_TRACK(b)
            v.SetStart(t.GetStart()); v.SetEnd(t.GetEnd()); v.SetLayer(t.GetLayer()); v.SetWidth(t.GetWidth())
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


def make_dsn(lifted, inp, nets, work, box):
    tree = sexpr.parse_file(inp)
    minima = keepout.board_minima(Path(inp).with_suffix(".kicad_pro"))
    dsn = work / "r.dsn"
    kicad_py.run("export-dsn", lifted, dsn)
    text, _ = keepout.strip_permissive_keepouts(dsn.read_text(), keepout.permissive_zone_polygons(tree))
    text, _ = keepout.power_layers_to_signal(text)
    text = text.replace("(type route)", "(type protect)")
    text = keepout.clamp_dsn(keepout.patch_dsn(text, keepout.netless_items(tree)), minima)
    text = keepout.inflate_edge_keepouts(text, minima.get("min_copper_edge_clearance", 0))[0]
    text = rules.apply_board_rules(text, tree, minima)[0]
    text, dropped = R.keep_nets(text, set(nets))
    text, nl = add_keepouts(text, box)
    dsn.write_text(text)
    return dsn, minima


def run_fr(dsn, ses, minima, inp, out, extra, work, lifted, nets):
    cmd = [str(base.FREEROUTING), "-de", str(dsn), "-do", str(ses), "-mt", "1",
           f"--router.job_timeout={base._hms(FR_S)}", "--router.fanout.enabled=false"] + extra
    if ses.exists():
        ses.unlink()
    with open(work / "fr.log", "w") as lf:
        try:
            subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, timeout=FR_S + 30, cwd=work)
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
    merge(lifted, imp, nets, out)
    F.refill(out)
    return None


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
    W = OUT / "s2work" / short
    W.mkdir(parents=True, exist_ok=True)
    base_b = W / "base.kicad_pcb"
    shutil.copyfile(routed, base_b); F._sidecars(routed, base_b); F.refill(base_b)
    bd = F.drc(base_b)
    bk, bopen = F.vkeys(bd), open_by_net(bd)
    sdd = S.Side(d, clear)
    sb = S.Side(A.parse_board(base_b), clear)
    rows = []
    for wi, win in enumerate(wins[:n]):
        wb = [win[0] - MARGIN, win[1] - MARGIN, win[2] + MARGIN, win[3] + MARGIN]
        w = W / f"w{wi}"
        w.mkdir(exist_ok=True)
        t0 = time.monotonic()
        ci = cut(base_b, w / "lifted.kicad_pcb", wb)
        nets = ci.pop("nets")
        row0 = {"board": short, "win": win, "lifted_nets": len(nets), **ci}
        dsn, minima = make_dsn(w / "lifted.kicad_pcb", inp, nets, w, [wb[0] - RING, wb[1] - RING, wb[2] + RING, wb[3] + RING])
        t_prep = time.monotonic() - t0
        o0, s0 = sec(sdd, sb, bundles, win, 0)
        for arm in arms:
            extra = [] if arm == "A" else [f"--router.scoring.via_costs={VIA_B}"]
            t1 = time.monotonic()
            out = w / f"out{arm}.kicad_pcb"
            err = run_fr(dsn, w / f"r{arm}.ses", minima, inp, out, extra, w, w / "lifted.kicad_pcb", nets)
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
            (OUT / "s2").mkdir(exist_ok=True)
            json.dump(rows, open(OUT / "s2" / (short + ".json"), "w"), indent=1)


def table():
    rows = []
    for s in BOARDS:
        p = OUT / "s2" / (s + ".json")
        if p.exists():
            rows += json.load(open(p))
    L = ["| board | window | arm | lifted nets | tracks/vias cut | whole | left open | new DRC | vias b->a | sbs mm b->a (designer) | score b->a | route s | note |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    ok = {}
    for r in rows:
        key = (r["board"], tuple(r["win"]))
        good = r.get("whole") and not r.get("new_drc") and r.get("t_route", 99) < 60
        ok[key] = ok.get(key, False) or bool(good)
        L.append("| {} | {} | {} | {} | {}/{} | {} | {} | {} | {} | {} ({}) | {} | {} | {} |".format(
            r["board"], [round(v) for v in r["win"][:2]], r["arm"], r["lifted_nets"], r["tracks"], r["vias"],
            "y" if r.get("whole") else "n", r.get("left_open", "-"), json.dumps(r.get("new_drc", "-")),
            "->".join(map(str, r.get("vias", ["-"]))), "->".join(map(str, r.get("sbs", ["-"]))), r.get("sbs_designer", "-"),
            "->".join(map(str, r.get("score", ["-"]))), r.get("t_route"), r.get("error") or ""))
    L.append("")
    L.append(f"Windows put back whole by some arm, no new DRC, under 60 s: {sum(ok.values())} of {len(ok)} (go bar: 8 of 12).")
    (OUT / "s2.md").write_text("\n".join(L) + "\n")
    print(L[-1])


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table()
    else:
        arms = "AB"
        n = 3
        if "--arms" in sys.argv:
            arms = sys.argv[sys.argv.index("--arms") + 1].replace(",", "")
        if "--n" in sys.argv:
            n = int(sys.argv[sys.argv.index("--n") + 1])
        run_board(sys.argv[2], arms, n)
