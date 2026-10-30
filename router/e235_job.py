"""E235 (default off): our planner lays the PA bus AND the 16 nets it pushes out on P8000, then Router v40 finishes.
Input: runs/builder/e229s/H/input.kicad_pcb (E229 H: designer copper locked, PA bus + 16 pushed-out nets empty; its open
connections ARE the 24 nets). Stage 1 plan: router/core/plan.py's negotiated plan (bundles + singles together, singles kept
as one-wire bundles). Stage 2 lay: router/core/guided.py (ribbons.py helpers), copper LOCKED. Stage 3: Router v40 unchanged
(router.fr_keepout, e14 time plan, PCB_STAGES=1, PCB_E190=1), autopsy + DRC per route.
usage: e235_job.py [--out runs/builder/e235] [--runs 2] [--lay-only]
Launch: tools/gpu-run e235 uv run python router/e235_job.py --out runs/builder/e235 --runs 2"""
import json
import os
import shutil
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "router"))
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
NAME = "pcbench__" + "P8000"
H_DIR = ROOT / "runs/builder/e229s/H"


def arg(n, d=None):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d


def see_copper(g, b, rules, keep):
    """Mark not free every track/via/arc of the input whose net is not in keep (inflated by clearance + width/2)."""
    import numpy as np
    from shapely.geometry import LineString, Point
    from shapely import contains_xy
    res, L = g.res, g.L
    H, W = g.free.shape[1:]
    infl = rules["clearance"] + rules["default_width"] / 2
    nm = b["nets"]

    def stamp(geom, mask):
        x0, y0, x1, y1 = geom.bounds
        ia, ib = max(int((x0 - g.x0) / res), 0), min(int((x1 - g.x0) / res) + 2, W)
        ja, jb = max(int((y0 - g.y0) / res), 0), min(int((y1 - g.y0) / res) + 2, H)
        if ia >= ib or ja >= jb:
            return
        X, Y = np.meshgrid(g.x0 + (np.arange(ia, ib) + 0.5) * res, g.y0 + (np.arange(ja, jb) + 0.5) * res)
        hit = contains_xy(geom, X, Y)
        for li in range(L):
            if mask >> li & 1:
                g.free[li, ja:jb, ia:ib] &= ~hit

    n = 0
    for t in b["tracks"]:
        if nm[t[6]] in keep:
            continue
        stamp(LineString([(t[0], t[1]), (t[2], t[3])]).buffer(t[4] / 2 + infl), 1 << t[5])
        n += 1
    for a in b.get("arcs", []):
        if nm[a[2]] in keep:
            continue
        pts = list(zip(a[3][0::2], a[3][1::2]))
        stamp(LineString(pts).buffer(a[1] / 2 + infl), 1 << a[0])
        n += 1
    for v in b["vias"]:
        if nm[v[4]] in keep:
            continue
        stamp(Point(v[0], v[1]).buffer(v[2] / 2 + infl), v[5])
        n += 1
    g.ex, g.ey = g._edge_caps()
    g._via_caps()
    return n


def fit_test(inp, cell):
    """Designer's own copper of the 24 nets onto the copper-aware grid: lanes used per cell edge vs capacity."""
    import numpy as np
    from router.core import plan as P
    A = P._autopsy()
    b = A.parse_board(Path(inp))
    rules = A.board_rules(inp)
    cj = json.load(open(H_DIR / "copy.json"))
    keep = set(cj["swap_nets"]) | set(cj["dropped_nets"])
    g = P.Grid(b, rules, cell=cell, util=None)
    see_copper(g, b, rules, keep)
    d = P.load_designer(A, ROOT / f"runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb", ROOT / "runs/builder/e235/tmp")
    ux, uy = np.zeros_like(g.ex), np.zeros_like(g.ey)
    for t in d["tracks"]:
        if d["nets"][t[6]] not in keep:
            continue
        x1, y1, x2, y2, li = t[0], t[1], t[2], t[3], t[5]
        for vert in (True, False):
            if vert:
                ax, ay, bx, by, u, org, org2, n2, n1 = x1, y1, x2, y2, ux, g.x0, g.y0, g.ny, g.nx - 1
            else:
                ax, ay, bx, by, u, org, org2, n2, n1 = y1, x1, y2, x2, uy, g.y0, g.x0, g.nx, g.ny - 1
            lo, hi = sorted((ax, bx))
            if bx == ax:
                continue
            for i in range(max(int((lo - org) / cell), 0), min(int((hi - org) / cell), n1)):
                c = org + (i + 1) * cell
                if not (lo < c <= hi):
                    continue
                o = ay + (by - ay) * (c - ax) / (bx - ax)
                jj = int((o - org2) / cell)
                if 0 <= jj < n2:
                    if vert:
                        u[li, jj, i] += 1
                    else:
                        u[li, i, jj] += 1
    return dict(cell=cell, edges_used=int((ux > 0).sum() + (uy > 0).sum()),
                overused_edges=int((ux > g.ex).sum() + (uy > g.ey).sum()),
                overuse_lanes=int((ux - g.ex).clip(0).sum() + (uy - g.ey).clip(0).sum()),
                zero_cap_used=int(((ux > 0) & (g.ex == 0)).sum() + ((uy > 0) & (g.ey == 0)).sum()))


def plan_region(inp, out):
    """plan_board's search on every open connection of inp, but keep the singles (one-wire bundles) in the output."""
    from router.core import plan as P
    A = P._autopsy()
    b = A.parse_board(Path(inp))
    rules = A.board_rules(inp)
    cj = json.load(open(H_DIR / "copy.json"))
    keep = set(cj["swap_nets"]) | set(cj["dropped_nets"])   # the 8 PA nets + the 16 pushed out
    seg = [x for x in A.ratsnest(b, max_pads=5000) if b["nets"][x[4]] in keep]
    found = A.find_bundles(b, inp, seg)
    cell = float(arg("--cell", 2.5))
    g = P.Grid(b, rules, cell=cell, util=None)
    if "--see-copper" in sys.argv:
        see_copper(g, b, rules, keep)
    inb = set()
    for bd in found:
        for pa, pb in zip(bd["ends_a"], bd["ends_b"]):
            inb.add((tuple(pa), tuple(pb)))
            inb.add((tuple(pb), tuple(pa)))
    singles = []
    for s in seg:
        if A._is_power(b["nets"][s[4]]):
            continue
        pa, pb = (round(s[0], 2), round(s[1], 2)), (round(s[2], 2), round(s[3], 2))
        if (pa, pb) in inb:
            continue
        singles.append({"wires": 1, "ends_a": [list(pa)], "ends_b": [list(pb)], "nets": [b["nets"][s[4]]],
                        "a": None, "b": None, "order": [0]})
    allb = found + singles
    plans, stats, _ = P.plan_bundles(g, allb, via_cost=2.0, nbund=len(found))
    stats.pop("over_list", None)
    stats.update(bundles=len(found), singles=len(singles), unplanned=sum(1 for p in plans if p is None))
    res = {"board": str(inp), "rules": {k: rules[k] for k in ("clearance", "default_width", "via")},
           "grid": {"cell_mm": cell, "x0": g.x0, "y0": g.y0, "nx": g.nx, "ny": g.ny, "layers": b["layers"]}, "stats": stats,
           "bundles": [dict(nets=bd["nets"], wires=bd["wires"], a=bd.get("a"), b=bd.get("b"), order=bd["order"],
                            ends_a=bd["ends_a"], ends_b=bd["ends_b"], pitch_a=bd.get("pitch_a"), pitch_b=bd.get("pitch_b"), plan=pl)
                       for bd, pl in zip(allb, plans)]}
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / "plan.json").write_text(json.dumps(res))
    return res


def sh(cmd, **kw):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, **kw)


def drc(board, outj):
    sh([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output", str(outj), str(board)],
       timeout=900)
    try:
        return dict(Counter(v["type"] for v in json.loads(Path(outj).read_text())["violations"]))
    except Exception as e:  # noqa: BLE001
        return {"error": repr(e)[:100]}


def lay(out):
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        shutil.copyfile(H_DIR / ("input" + ext), out / ("plain_input" + ext))
    t0 = time.time()
    pr = plan_region(out / "plain_input.kicad_pcb", out / "plan")
    g = sh(["/usr/bin/python3", "router/core/guided.py", str(out / "plain_input.kicad_pcb"), str(out / "plan/plan.json"),
            str(out / "laid.kicad_pcb"), str(out / "laid_report.json"), "--lock"])
    if g.returncode:
        raise SystemExit("guided: " + g.stderr[-400:])
    summ = json.loads(g.stdout.strip().splitlines()[-1])
    rep = json.loads((out / "laid_report.json").read_text())["bundles"]
    single_ok = sum(r["laid"] for r in rep if r["wires"] == 1)
    bund = [r for r in rep if r["wires"] > 1]
    res = dict(plan=pr["stats"], lay=summ, singles_laid=single_ok, bundle_laid=[(r["wires"], r["laid"]) for r in bund],
               nets_total=sum(r["wires"] for r in rep), laid_total=sum(r["laid"] for r in rep), s=round(time.time() - t0, 1))
    res["drc_laid"] = drc(out / "laid.kicad_pcb", out / "drc_laid.json")
    (out / "lay.json").write_text(json.dumps(res, indent=1))
    return res


def route(out, k):
    from eval import budget
    d = out / f"R{k}"
    d.mkdir(exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        src = out / ("laid" + ext) if ext == ".kicad_pcb" else out / ("plain_input" + ext)
        shutil.copyfile(src, d / ("input" + ext))
    bud = min(14400.0, max(600.0, 6.0 * budget.for_board("dev-v2-rs2", NAME)["required"]))
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1", E161_OUT="e235")
    t1 = time.time()
    with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
        p = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"),
                            str(int(bud)), "0"] + FLAGS, cwd=ROOT, env=env, stdout=lo, stderr=er)
    res = dict(run=k, budget_s=int(bud), route_s=round(time.time() - t1, 1), exit=p.returncode)
    if (d / "routed.kicad_pcb").exists():
        plain = d / "plain_input.kicad_pcb"
        shutil.copyfile(ROOT / f"runs/structure-freeze/dev-v2-rs2/{NAME}/input.kicad_pcb", plain)
        for ext in (".kicad_pro", ".kicad_dru"):
            shutil.copyfile(ROOT / f"runs/structure-freeze/dev-v2-rs2/{NAME}/input{ext}", plain.with_suffix(ext))
        res["drc"] = drc(d / "routed.kicad_pcb", d / "drc.json")
        sh(["python3", "tools/autopsy.py", "board", str(d / "routed.kicad_pcb"), "--input", str(plain), "--designer",
            str(ROOT / f"runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb"), "--json", str(d / "autopsy.json")], timeout=900)
    (d / "run.json").write_text(json.dumps(res, indent=1))
    return res


def main():
    out = Path(arg("--out", str(ROOT / "runs/builder/e235")))
    out.mkdir(parents=True, exist_ok=True)
    if "--fit" in sys.argv:
        for c in (2.5, 1.25):
            print(json.dumps(fit_test(H_DIR / "input.kicad_pcb", c)), flush=True)
        return
    r = lay(out)
    print(json.dumps(r), flush=True)
    if "--lay-only" in sys.argv:
        return
    allr = []
    for k in range(1, int(arg("--runs", 2)) + 1):
        allr.append(route(out, k))
        print(json.dumps(allr[-1]), flush=True)
    (out / "summary.json").write_text(json.dumps(dict(lay=r, routes=allr), indent=1))


if __name__ == "__main__":
    main()
