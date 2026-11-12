"""E492: Aleste, ONE job, 3 arms (A plain, P designer bus movable, O E485 one-layer F.Cu bus movable; all items type normal, nothing fixed). Launch (bare): tools/gpu-run e492 uv run python router/e492_launch.py. Dry: --dry.
"""
"""E491 (copy of e487_launch.py): Aleste, arms P (bus planned, type normal, no E487_LOCK_BUS) and C2 (= E487 arm C repeat). Launch (bare): tools/gpu-run e491 uv run python router/e491_launch.py. Dry: --dry. Per-arm rows add fallback batches/wasted seconds."""
"""E487 (copy of e485_launch.py): arms A, A2 (second plain copy = noise band) and C (designer bus, E487_LOCK_BUS=1: the bus wins legalize clashes and is exempt from dangling clean-up). Launch (bare): tools/gpu-run e487 uv run python router/e491_launch.py
Original doc: E485 s3: Aleste A/B/C in ONE job, same time plan as E482's plain copies (budget = min(14400, max(600, 6*required))).
Base = fr-keepout v63/v64 (PCB_E190=1 PCB_E329=1 PCB_WITH_RULES=1, flags of E482). The base plan data/trunks/<key>.json
holds the old KK0/KK1/KK2 copper (movable, normal).
  A = plain: base plan as is (as E482 PLAINa).
  B = A, with the KK0/1/2 wires of the plan replaced by the E485 s2 bus (data/trunks-e485-F: diagonal, F.Cu, no vias,
      with fans), every bus wire type "fix" (locked in the DSN, merged back after import: E322_TRUNKS + E477_MIXED=1).
  C = A, with them replaced by the DESIGNER's KK copper (data/trunks-e484: both layers, round the edge, end vias), same locking.
Plans for B and C are built to runs/builder/e485/plans/<arm>/<key>.json at start (same code in --dry and in the job).
usage: e485_launch.py [--dry] [--arms A,B,C] [--jobs 3] [--frac 1.0]
Launch (step s4, bare): tools/gpu-run e485 uv run python router/e485_launch.py
Rows: runs/builder/e485/<arm>/rows.json: opens, classes, vias, bus mm (count-once, consecutive pairs KK0-1, KK1-2) and bus vias at
01-import (first stage snapshot whose stage id has "import") and in the final board, unchanged checker hits on the bus copper of
each, open crossers named. Dry-run: plans, planned mm, planned checker, crosser names, ETA; no board run."""
import json, os, shutil, subprocess, sys, time, importlib.util, math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
FR = ROOT / "runs/structure-freeze/dev-v2-rs2"
BOARD = "pcbench__Aleste-520EX_aleste"
KEY = "1efb10c525127ea8"
KK = ["/Clocks & CRTC/KK0", "/Clocks & CRTC/KK1", "/Clocks & CRTC/KK2"]
BUS_TYPE = {"P": "normal", "O": "normal"}   # P: bus planned but movable; C2: exact repeat of E487 arm C
BUS_DIR = {"P": "data/trunks-e484", "S": "runs/builder/e511/seed"}
BUS_TYPE["S"] = "normal"
BUS_DIR["V"] = "runs/builder/e511/seedV"   # arm V: v63 own KK0-2 copper with vias, movable; only with --arm-v
BUS_TYPE["V"] = "normal"
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


OUT = ROOT / arg("--out", "runs/builder/e511")

dry = "--dry" in sys.argv
jobs = int(arg("--jobs", 6))
arms = arg("--arms", "A0,P0,S0,A1,P1,S1,A2,P2,S2").split(",")
if any(x[0] == "V" for x in arms) and "--arm-v" not in sys.argv:
    sys.exit("arm V needs --arm-v")
frac = float(arg("--frac", 1.0))
_ap = None


def ap():
    global _ap
    if _ap is None:
        sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
        _ap = importlib.util.module_from_spec(sp)
        sys.modules["autopsy"] = _ap
        sp.loader.exec_module(_ap)
    return _ap


def budget():
    return 9872.0 * frac   # fixed = E487 arm C's budget_s (eval.budget now gives 9912)
    from eval import budget as Bd
    return int(min(14400.0, max(600.0, 6.0 * Bd.for_board("dev-v2-rs2", BOARD)["required"]))) * frac


def make_plan(arm, tag=None):
    """full plan for B/C: base plan minus KK wires plus the bus (all bus wires/vias type fix). Returns path."""
    base = json.load(open(ROOT / "data/trunks" / (KEY + ".json")))
    bus = json.load(open(ROOT / BUS_DIR[arm] / (KEY + ".json")))
    base["segments"] = [s for s in base["segments"] if s["net"] not in KK] + [dict(s, type=BUS_TYPE[arm]) for s in bus["segments"]]
    base["vias"] = [v for v in base.get("vias", []) if v["net"] not in KK] + [dict(v, type=BUS_TYPE[arm]) for v in bus.get("vias", [])]
    d = OUT / "plans" / (tag or arm)
    d.mkdir(parents=True, exist_ok=True)
    (d / (KEY + ".json")).write_text(json.dumps(base))
    return d / (KEY + ".json")


def plan_stats(path):
    """planned bus mm count-once, wire mm, vias, from the plan file the job loads (type-fix KK items)."""
    a = ap()
    p = json.load(open(path))
    segs = {n: [(s["a"][0], s["a"][1], s["b"][0], s["b"][1], s["w"], 0 if s["layer"] == "F.Cu" else 1)
                for s in p["segments"] if s["net"] == n] for n in KK}
    return dict(sbs_mm=round(sum(a._side_by_side(segs[KK[i]], segs[KK[i + 1]]) for i in range(2)), 1),
                wire_mm={n[-3:]: round(sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in segs[n]), 1) for n in KK},
                vias=sum(1 for v in p.get("vias", []) if v["net"] in KK), n_segs=sum(len(v) for v in segs.values()))


def board_stats(board):
    """same measure on a board file: bus mm count-once, wire mm, vias on bus nets."""
    a = ap()
    bb = a.parse_board(Path(board))
    segs = a._segs_by_net(bb)
    nets = bb["nets"]
    nv = sum(1 for v in bb["vias"] if nets[v[4]] in KK)
    return dict(sbs_mm=round(sum(a._side_by_side(segs.get(KK[i]), segs.get(KK[i + 1])) for i in range(2)), 1),
                wire_mm={n[-3:]: round(sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in segs.get(n, [])), 1) for n in KK}, vias=nv)


def board_bus_plan(board, arm):
    """write the bus copper of a board as a bus-only plan dir (data/trunks-e485-chk-<arm>) for the unchanged checker."""
    bb = ap().parse_board(Path(board))
    nets = bb["nets"]
    ln = lambda i: "F.Cu" if i == 0 else "B.Cu"
    segs = [dict(net=nets[t[6]], layer=ln(t[5]), w=t[4], a=[t[0], t[1]], b=[t[2], t[3]], type="fix") for t in bb["tracks"] if nets[t[6]] in KK]
    vias = [dict(net=nets[v[4]], x=v[0], y=v[1], dia=v[2], drill=v[3], type="fix", hop=None) for v in bb["vias"] if nets[v[4]] in KK]
    d = ROOT / ("data/trunks-e485-chk-" + arm)
    d.mkdir(exist_ok=True)
    (d / (KEY + ".json")).write_text(json.dumps(dict(stats={}, segments=segs, vias=vias, board_key=KEY, board="Aleste")))
    return "data/trunks-e485-chk-" + arm


def checker(plan_dir, tag):
    r = subprocess.run([sys.executable, "scripts/e483_run481b.py", plan_dir, tag], cwd=ROOT, capture_output=True, text=True)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])["items_with_a_hit"]
    except Exception:
        return "chkerr:" + (r.stderr or r.stdout)[-80:]


def crossers(arm, finalboard):
    """net names whose wires on a bus layer cross a bus wire (properly intersect), from a board's non-KK copper vs the arm's bus plan."""
    a = ap()
    bus = json.load(open(ROOT / BUS_DIR[arm] / (KEY + ".json")))["segments"]
    bb = a.parse_board(Path(finalboard))
    nets = bb["nets"]
    def ccw(p, q, r): return (r[1] - p[1]) * (q[0] - p[0]) - (q[1] - p[1]) * (r[0] - p[0])
    def inter(p, q, r, s): return ccw(p, r, s) * ccw(q, r, s) < 0 and ccw(p, q, r) * ccw(p, q, s) < 0
    out = set()
    for t in bb["tracks"]:
        n = nets[t[6]]
        if not n or n in KK:
            continue
        L = "F.Cu" if t[5] == 0 else "B.Cu"
        for s in bus:
            if s["layer"] == L and inter((t[0], t[1]), (t[2], t[3]), s["a"], s["b"]):
                out.add(n); break
    return sorted(out)


def one(arm):
    arm, seed = arm[0], arm[1:]
    full = arm + seed
    bud = budget()
    d = OUT / full
    cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(int(bud)), seed] + FLAGS
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1", PCB_E329="1", E329_PLAN_DIR="data/trunks")
    for k in ("E322_TRUNKS", "E329_TRUNK_TYPE", "E477_MIXED", "PCB_POUR_GUARD", "E432_FLOOR", "PCB_E464", "E487_LOCK_BUS"):
        env.pop(k, None)
    if arm != "A":
        pf = make_plan(arm, full)
        env.update(E329_PLAN_DIR=str(pf.parent), E322_TRUNKS=str(pf), E329_TRUNK_TYPE="normal", E477_MIXED="1")
    row = dict(arm=full, arm_kind=arm, seed=int(seed), budget_s=bud)
    row["env"] = {k: env.get(k) for k in sorted(env) if k.startswith(("E3", "E4", "PCB_"))}
    if dry:
        return row
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        s = FR / BOARD / ("input" + ext)
        if s.exists():
            shutil.copy(s, d / ("input" + ext))
    t0 = time.time()
    with open(d / "log.json", "w") as lo, open(d / "err.log", "w") as er:
        p = subprocess.run(cmd, cwd=ROOT, env=env, stdout=lo, stderr=er)
    row.update(exit=p.returncode, route_s=round(time.time() - t0, 1))
    fin = d / "routed.kicad_pcb"
    try:
        if fin.exists():
            a = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", str(fin), "--input", str(d / "input.kicad_pcb")],
                               cwd=ROOT, capture_output=True, text=True)
            (d / "autopsy.json").write_text(a.stdout)
            r = json.JSONDecoder().raw_decode(a.stdout)[0]
            row.update(opens=r.get("opens"), classes=r.get("classes"), vias_total=r.get("vias", {}).get("ours"))
            row["final"] = board_stats(fin)
            row["final"]["chk_hits"] = checker(board_bus_plan(fin, full + "-final"), "e511_" + full + "_final")
            open_nets = sorted({o["net"] for o in r.get("list", [])})
            row["open_nets"] = open_nets
            if arm in BUS_DIR:
                cr = crossers(arm, fin)
                row["crossers_open"] = [n for n in cr if n in set(open_nets)]
        sd = d / "stages"
        imp = [json.loads(l) for l in (sd / "trace.jsonl").read_text().splitlines()] if (sd / "trace.jsonl").exists() else []
        imp = [x for x in imp if "import" in x["stage"]]
        if imp:
            f = sd / imp[0]["file"]
            row["import"] = dict(board_stats(f), file=imp[0]["file"])
            row["import"]["chk_hits"] = checker(board_bus_plan(f, full + "-import"), "e511_" + full + "_import")
    except Exception as e:
        row["score_err"] = str(e)[:120]
    try:
        lg = json.loads((d / "log.json").read_text().strip().splitlines()[-1] if False else next(l for l in (d / "log.json").read_text().splitlines() if l.startswith("{")))
        bt = lg.get("fallback", {}).get("batches", [])
        row["fallback"] = dict(batches=len(bt), accepted_batches=sum(1 for b in bt if b["accepted"]), wasted_s=round(sum(b["s"] for b in bt if not b["accepted"]), 1), fallback_s=lg.get("fallback_s"), fr_unrouted=lg.get("fr_final", {}).get("unrouted"))
    except Exception as e:
        row["log_err"] = str(e)[:80]
    (d / "rows.json").write_text(json.dumps(row, indent=1))
    return row


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if dry:
        info = {}
        for a_ in arms:
            r = one(a_)
            k = a_[0]
            if k == "A":
                pl = json.load(open(ROOT / "data/trunks" / (KEY + ".json")))
            else:
                pf = make_plan(k)
                pl = json.load(open(pf))
                info[a_ + "_planned"] = plan_stats(pf)
            info[a_] = dict(env=r["env"], fixed_plan_items=sum(1 for x in pl["segments"] + pl.get("vias", []) if x.get("type") == "fix"),
                            kk_vias=sum(1 for v in pl.get("vias", []) if v["net"] in KK),
                            kk_types=sorted({x.get("type") for x in pl["segments"] if x["net"] in KK}))
        tot = sum(budget() for _ in arms)
        info["eta"] = dict(budget_s_per_arm=budget(), runs=len(arms), jobs=jobs, hours=round(tot / min(jobs, len(arms)) / 3600, 2))
        (OUT / "s1_dry.json").write_text(json.dumps(info, indent=1))
        print(json.dumps(info)[:1800])
        sys.exit(0)
    with ThreadPoolExecutor(jobs) as ex:
        res = list(ex.map(one, arms))
    (OUT / "summary.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res)[:3000])
