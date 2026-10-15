"""pcb-fpxu step 5 part 2 (informational): draw planned lanes as fixed wires, route one board with Freerouting
twice (A: v25 alone, B: lanes fixed). System python3 (pcbnew). Usage: lanes_trial.py <board> [budget_s]
Writes runs/builder/pcb-fpxu/step5b/<board>/ ; prints one JSON line."""
import json
import math
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
try:
    import pcbnew  # noqa: E402
except ImportError:
    pcbnew = None
if pcbnew:
    from router.fr_keepout import groups, coarse_grid, plan_input, corridors  # noqa: E402

NM = 1e6


def strip(src, dst):
    b = pcbnew.LoadBoard(str(src))
    for t in list(b.GetTracks()):
        b.Remove(t)
    b.Save(str(dst))


def side_mid(g, key):
    kind, _, ix, iy = key
    c = g.cell
    if kind == "h":
        return (g.x0 + (ix + 1) * c, g.y0 + (iy + 0.5) * c)
    return (g.x0 + (ix + 0.5) * c, g.y0 + (iy + 1) * c)


def seg_hits(p, q, rect, r):
    """segment p-q within r of rect (xmin, ymin, xmax, ymax)."""
    n = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) / 0.2))
    for k in range(n + 1):
        x = p[0] + (q[0] - p[0]) * k / n
        y = p[1] + (q[1] - p[1]) * k / n
        if rect[0] - r <= x <= rect[2] + r and rect[1] - r <= y <= rect[3] + r:
            return True
    return False


def plan_lanes(src):
    req = plan_input.required_path("pcbench__" + src.parent.name) or plan_input.required_path(src.parent.name)
    d = plan_input.load(src, req)
    pitch = d["width"] + d["clearance"]
    gs = groups.find_groups(d["conns"], pitch, reach_pitches=4.0, strict=True)
    layers = ["F.Cu", "B.Cu"]
    grid = coarse_grid.CoarseGrid(d["bbox"], 4 * pitch, pitch, layers)
    grid.add_board(d, layers)
    r = corridors.place_corridors(gs, grid, {"pitch": pitch}, d["conns"])
    by_id = {c["id"]: c for c in d["conns"]}
    from router.fr_keepout import lanes as L
    lanes, st = L.draw_lanes(d, gs, grid, r["placed"], by_id, side_mid)
    st["groups_found"] = len(gs)
    return lanes, st
    for p in r["placed"]:
        g = gs[p["group"]]
        pts = [side_mid(grid, k) for k in reversed(p["sides"])]  # sides were collected t -> s
        if len(pts) < 2:
            continue
        pts = pts[::-1] if False else pts
        ux, uy = g["dir"]
        # orient the point list along dir
        if (pts[-1][0] - pts[0][0]) * ux + (pts[-1][1] - pts[0][1]) * uy < 0:
            pts = pts[::-1]
        # rank connections across the run
        def off(c):
            return sum(((q[0] * -uy) + (q[1] * ux)) for q in (by_id[c]["a"], by_id[c]["b"])) / 2
        order = sorted(g["conns"], key=off)
        n = len(order)
        for k, cid in enumerate(order):
            o = (k - (n - 1) / 2) * pitch
            poly = []
            for i, q in enumerate(pts):  # offset by bisector of the adjacent segment normals
                dirs = []
                if i > 0:
                    dirs.append((q[0] - pts[i - 1][0], q[1] - pts[i - 1][1]))
                if i + 1 < len(pts):
                    dirs.append((pts[i + 1][0] - q[0], pts[i + 1][1] - q[1]))
                nx = ny = 0.0
                ms = []
                for dx, dy in dirs:
                    L = math.hypot(dx, dy) or 1
                    ms.append((-dy / L, dx / L))
                nx = sum(m[0] for m in ms)
                ny = sum(m[1] for m in ms)
                L = math.hypot(nx, ny) or 1
                nx, ny = nx / L, ny / L
                cosh = max(0.5, (ms[0][0] * nx + ms[0][1] * ny)) if ms else 1
                poly.append((q[0] + nx * o / cosh, q[1] + ny * o / cosh))
            net = by_id[cid]["net"]
            bad = False
            r_ = d["width"] / 2 + d["clearance"]
            for rect, ly in pads:
                if ly and p["layer"] not in ly:
                    continue
                for a, b in zip(poly, poly[1:]):
                    if seg_hits(a, b, rect, r_):
                        bad = True
                        break
                if bad:
                    break
            if bad:
                dropped += 1
                continue
            lanes.append({"net": net, "layer": p["layer"], "poly": poly, "width": d["width"]})
    return lanes, {"groups": len(gs), "placed": len(r["placed"]), "lanes": len(lanes), "dropped": dropped}


def add_lanes(src, dst, lanes):
    b = pcbnew.LoadBoard(str(src))
    for ln in lanes:
        net = b.FindNet(ln["net"])
        if net is None:
            continue
        for a, c in zip(ln["poly"], ln["poly"][1:]):
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(pcbnew.VECTOR2I(int(a[0] * NM), int(a[1] * NM)))
            t.SetEnd(pcbnew.VECTOR2I(int(c[0] * NM), int(c[1] * NM)))
            t.SetWidth(int(ln["width"] * NM))
            t.SetLayer(b.GetLayerID(ln["layer"]))
            t.SetNet(net)
            b.Add(t)
    b.Save(str(dst))


def route(board, out, budget):
    from router.fr_keepout import __main__ as frm
    return frm.route(board, out, budget, 0)


def _wd(bid):
    return ROOT / "runs/builder/pcb-fpxu/step5b" / bid


def mode_strip(bid):
    from router.learn.label_boards import fixture_path
    src = fixture_path(bid)
    # near boards: the raw fixture fails KiCad's DSN export; the suite input (same board, normalised) works
    suite_in = ROOT / "runs/suites/dev-v2" / ("pcbench__" + bid) / "input.kicad_pcb"
    # cause of export-dsn False (pcb-fpxu window 5): raw fixtures are old-format files; the suite input is the
    # same board resaved by KiCad 9, which exports. Use it whenever it exists.
    if suite_in.exists():
        src = suite_in
    wd = _wd(bid)
    if wd.exists():
        shutil.rmtree(wd)
    wd.mkdir(parents=True)
    bare = wd / "bare.kicad_pcb"
    strip(src, bare)
    for ext in (".kicad_pro", ".kicad_dru"):
        if src.with_suffix(ext).exists():
            shutil.copyfile(src.with_suffix(ext), bare.with_suffix(ext))
    print("stripped")


def mode_plan(bid):
    wd = _wd(bid)
    lanes, st = plan_lanes(wd / "bare.kicad_pcb")
    (wd / "lanes.json").write_text(json.dumps(lanes))
    (wd / "plan.json").write_text(json.dumps(st))
    print(json.dumps(st))


def mode_add(bid):
    wd = _wd(bid)
    lanes = json.loads((wd / "lanes.json").read_text())
    lb = wd / "lanes.kicad_pcb"
    add_lanes(wd / "bare.kicad_pcb", lb, lanes)
    for ext in (".kicad_pro", ".kicad_dru"):
        if (wd / "bare.kicad_pcb").with_suffix(ext).exists():
            shutil.copyfile((wd / "bare.kicad_pcb").with_suffix(ext), lb.with_suffix(ext))
    print("added", len(lanes))


def mode_route(bid, budget):
    from router.fr_keepout import keepout
    wd = ROOT / "runs/builder/pcb-fpxu/step5b" / bid
    res = {"board": bid, "plan": json.loads((wd / "plan.json").read_text())}
    which = sys.argv[4] if len(sys.argv) > 4 else "AB"
    if "A" in which:
        (wd / "A").mkdir(exist_ok=True)
        t = time.monotonic()
        res["A"] = route(wd / "bare.kicad_pcb", wd / "A/out.kicad_pcb", budget)
        res["A_s"] = round(time.monotonic() - t)
    if "B" in which:
        orig = keepout.patch_dsn
        keepout.patch_dsn = lambda text, items: orig(text.replace("(type route)", "(type fix)"), items)
        (wd / "B").mkdir(exist_ok=True)
        t = time.monotonic()
        res["B"] = route(wd / "lanes.kicad_pcb", wd / "B/out.kicad_pcb", budget)
        res["B_s"] = round(time.monotonic() - t)
        keepout.patch_dsn = orig
    if "C" in which:
        from router.fr_keepout import keepout as _k
        orig = _k.patch_dsn
        _k.patch_dsn = lambda text, items: orig(text.replace("(type route)", "(type fix)"), items)
        nb = wd / "nolanes.kicad_pcb"
        for ext in ("", ".kicad_pro", ".kicad_dru"):
            sp = wd / ("bare.kicad_pcb" if not ext else "bare" + ext)
            if sp.exists():
                shutil.copyfile(sp, wd / ("nolanes.kicad_pcb" if not ext else "nolanes" + ext))
        (wd / "C").mkdir(exist_ok=True)
        t = time.monotonic()
        res["C"] = route(nb, wd / "C/out.kicad_pcb", budget)
        res["C_s"] = round(time.monotonic() - t)
        _k.patch_dsn = orig
    if "D" in which:
        (wd / "D").mkdir(exist_ok=True)
        t = time.monotonic()
        res["D"] = route(wd / "lanes.kicad_pcb", wd / "D/out.kicad_pcb", budget)
        res["D_s"] = round(time.monotonic() - t)
    (wd / ("result_%s.json" % which)).write_text(json.dumps(res, default=str, indent=1))
    print(json.dumps({k: (v if k in ("board", "plan", "A_s", "B_s", "C_s", "D_s") else
                          {x: v.get(x) for x in ("fr_final", "output", "freerouting_exit") if x in v})
                      for k, v in res.items()}, default=str)[:900])


if __name__ == "__main__":
    if sys.argv[1] in ("strip", "plan", "add"):
        {"strip": mode_strip, "plan": mode_plan, "add": mode_add}[sys.argv[1]](sys.argv[2])
    else:
        mode_route(sys.argv[2], float(sys.argv[3]))
