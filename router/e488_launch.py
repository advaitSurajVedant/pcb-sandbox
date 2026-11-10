"""E488 (from e487_launch.py): karabas-nano, arms A, A2 (two plain copies = noise band) and C (designer's whole-net copper of the
11 bus nets J5-RN5/RN5-U6 (KB4-KB7), J6-U2 (D3-D6), J5-U6 (SPECIAL, MAGIC, TURBO) held: type fix, E487_LOCK_BUS=1, plan data/trunks-e488).
Same router flags, env and time formula as E487. Launch (bare): tools/gpu-run e488 uv run python router/e488_launch.py
Rows: runs/builder/e488/karabas/<arm>/rows.json (opens, classes, vias, bus wire mm and vias at import and final). Dry: --dry."""
import json, os, shutil, subprocess, sys, time, importlib.util, math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
FR = ROOT / "runs/structure-freeze/dev-v2-rs2"
OUT = ROOT / "runs/builder/e488/karabas"
BOARD = "pcbench__karabas-nano_karabas-nano-revB"
KEY = "c82febb9497cd46e"
KK = ["/KB4", "/KB5", "/KB6", "/KB7", "/D3", "/D4", "/D5", "/D6", "/SPECIAL", "/MAGIC", "/TURBO"]
PAIRS = [(0, 1), (1, 2), (2, 3), (4, 5), (5, 6), (6, 7)]
BUS_DIR = {"C": "data/trunks-e488"}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


dry = "--dry" in sys.argv
jobs = int(arg("--jobs", 3))
arms = arg("--arms", "A,A2,C").split(",")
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
    from eval import budget as Bd
    return int(min(14400.0, max(600.0, 6.0 * Bd.for_board("dev-v2-rs2", BOARD)["required"]))) * frac


def make_plan(arm):
    """full plan for C: data/trunks-e488 (base plan minus the bus nets plus the designer copper, type fix). Returns path."""
    base = json.load(open(ROOT / BUS_DIR[arm] / (KEY + ".json")))
    d = OUT / "plans" / arm
    d.mkdir(parents=True, exist_ok=True)
    (d / (KEY + ".json")).write_text(json.dumps(base))
    return d / (KEY + ".json")


def plan_stats(path):
    """planned bus mm count-once, wire mm, vias, from the plan file the job loads (type-fix KK items)."""
    a = ap()
    p = json.load(open(path))
    segs = {n: [(s["a"][0], s["a"][1], s["b"][0], s["b"][1], s["w"], 0 if s["layer"] == "F.Cu" else 1)
                for s in p["segments"] if s["net"] == n] for n in KK}
    return dict(sbs_mm=round(sum(a._side_by_side(segs[KK[PAIRS[i][0]]], segs[KK[PAIRS[i][1]]]) for i, _ in enumerate(PAIRS)), 1),
                wire_mm={n: round(sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in segs[n]), 1) for n in KK},
                vias=sum(1 for v in p.get("vias", []) if v["net"] in KK), n_segs=sum(len(v) for v in segs.values()))


def board_stats(board):
    """same measure on a board file: bus mm count-once, wire mm, vias on bus nets."""
    a = ap()
    bb = a.parse_board(Path(board))
    segs = a._segs_by_net(bb)
    nets = bb["nets"]
    nv = sum(1 for v in bb["vias"] if nets[v[4]] in KK)
    return dict(sbs_mm=round(sum(a._side_by_side(segs.get(KK[PAIRS[i][0]]), segs.get(KK[PAIRS[i][1]])) for i, _ in enumerate(PAIRS)), 1),
                wire_mm={n: round(sum(math.hypot(s[2] - s[0], s[3] - s[1]) for s in segs.get(n, [])), 1) for n in KK}, vias=nv)


def board_bus_plan(board, arm):
    """write the bus copper of a board as a bus-only plan dir (data/trunks-e485-chk-<arm>) for the unchanged checker."""
    bb = ap().parse_board(Path(board))
    nets = bb["nets"]
    ln = lambda i: "F.Cu" if i == 0 else "B.Cu"
    segs = [dict(net=nets[t[6]], layer=ln(t[5]), w=t[4], a=[t[0], t[1]], b=[t[2], t[3]], type="fix") for t in bb["tracks"] if nets[t[6]] in KK]
    vias = [dict(net=nets[v[4]], x=v[0], y=v[1], dia=v[2], drill=v[3], type="fix", hop=None) for v in bb["vias"] if nets[v[4]] in KK]
    d = ROOT / ("data/trunks-e485-chk-" + arm)
    d.mkdir(exist_ok=True)
    (d / (KEY + ".json")).write_text(json.dumps(dict(stats={}, segments=segs, vias=vias, board_key=KEY, board="karabas")))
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
    bud = budget()
    d = OUT / arm
    cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"), str(int(bud)), "0"] + FLAGS
    env = dict(os.environ, PCB_STAGES="1", PCB_WITH_RULES="1", PCB_E190="1", PCB_E329="1", E329_PLAN_DIR="data/trunks")
    for k in ("E322_TRUNKS", "E329_TRUNK_TYPE", "E477_MIXED", "PCB_POUR_GUARD", "E432_FLOOR", "PCB_E464", "E487_LOCK_BUS"):
        env.pop(k, None)
    if arm not in ("A", "A2"):
        pf = make_plan(arm)
        env.update(E487_LOCK_BUS="1", E329_PLAN_DIR=str(pf.parent), E322_TRUNKS=str(pf), E329_TRUNK_TYPE="normal", E477_MIXED="1")
    row = dict(arm=arm, budget_s=bud)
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
            pass
            open_nets = sorted({o["net"] for o in r.get("list", [])})
            row["open_nets"] = open_nets
            if arm not in ("A", "A2"):
                pass
        sd = d / "stages"
        imp = [json.loads(l) for l in (sd / "trace.jsonl").read_text().splitlines()] if (sd / "trace.jsonl").exists() else []
        imp = [x for x in imp if "import" in x["stage"]]
        if imp:
            f = sd / imp[0]["file"]
            row["import"] = dict(board_stats(f), file=imp[0]["file"])
            pass
    except Exception as e:
        row["score_err"] = str(e)[:120]
    (d / "rows.json").write_text(json.dumps(row, indent=1))
    return row


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if dry:
        info = {}
        for a_ in arms:
            if a_ in ("A", "A2"):
                info["A"] = dict(plan="data/trunks (old KK, movable)", planned=plan_stats(ROOT / "data/trunks" / (KEY + ".json")))
                continue
            pf = make_plan(a_)
            info[a_] = dict(plan=str(pf.relative_to(ROOT)), bus_src=BUS_DIR[a_], planned=plan_stats(pf),
                            planned_check_hits="not run (checker is Aleste-only)")
        tot = sum(budget() for _ in arms)
        info["eta"] = dict(budget_s_per_arm=budget(), arms=len(arms), jobs=jobs, hours=round(tot / min(jobs, len(arms)) / 3600, 2))
        (OUT / "s3_dry.json").write_text(json.dumps(info, indent=1))
        print(json.dumps(info))
        sys.exit(0)
    with ThreadPoolExecutor(jobs) as ex:
        res = list(ex.map(one, arms))
    (OUT / "summary.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res)[:3000])
