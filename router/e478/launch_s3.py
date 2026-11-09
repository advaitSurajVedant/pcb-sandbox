"""E478 s3: Aleste only, plain v64 lay (A) vs per-stretch locked bus with 3-via hop rows (B) in the same job.
Plan: data/trunks-e478/1efb10c525127ea8.json (scripts/e478_s2.py; bus wires + planned vias all type fix; E477_MIXED merges fixed wires AND vias back).
Dry: --dry applies the plan to the input DSN and merges it into a copy of the starter board (bus mm, vias).
usage: tools/gpu-run e478-s3 uv run python router/e478/launch_s3.py [--tag s3] [--dry]
E477 text follows.
usage: tools/gpu-run e477-s4 uv run python router/e477/launch_s4.py [--fix D65-D79:fix,J5-RN5:normal,J5-U6:normal] [--frac 1.0] [--tag s4] [--dry]
--fix: bundle (pins a-b) : wire type (normal|fix). Default: only Aleste D65-D79 fixed (s3: 54% of its lane free in the ses, ends on pads);
karabas J5-RN5 / J5-U6 stay normal (s3: 77-79% of the lane taken by other nets, trunks end off pad: a fix would block crossers, E312/E458).
Arm B writes data/trunks-e478/<key>.json = the v64 plan (data/trunks) with "type" on each wire of a fixed bundle, runs with E322_TRUNKS=<that>,
E329_TRUNK_TYPE=normal, E477_MIXED=1 (trunk_fix.apply honours per-wire type; only fixed wires are merged back after import).
Rows: runs/builder/e478/<tag>/rows.jsonl (opens, classes, vias, count-once pair-mm per named bundle at import and final, crossers of fixed lanes
that end open). Exit 1 unless all arms have status ok."""
import argparse, json, os, shutil, subprocess, sys, time, importlib.util
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from router import e429_launch as L9

BOARDS = {"aleste": ("Aleste-520EX_aleste", "1efb10c525127ea8")}
BUNDLE_BOARD = {("D65", "D79"): "aleste"}
DEFAULT_FIX = "D65-D79:fix"


def _autopsy():
    sp = importlib.util.spec_from_file_location("autopsy", ROOT / "tools/autopsy.py")
    a = importlib.util.module_from_spec(sp)
    sys.modules["autopsy"] = a
    sp.loader.exec_module(a)
    return a


def bundle_nets(a, inp, ra, rb):
    bi = a.parse_board(Path(inp))
    bs = a.find_bundles(bi, str(inp), a.ratsnest(bi, max_pads=5000))
    return max([x for x in bs if {x["a"], x["b"]} == {ra, rb}], key=lambda x: len(x["nets"]))["nets"]


def parse_fix(s):
    d = {}
    for t in s.split(","):
        b, ty = t.split(":")
        ra, rb = b.split("-")
        assert ty in ("normal", "fix"), ty
        d[(ra, rb)] = ty
    return d


def make_plan(a, board, inp, fixmap):
    """plan json with per-wire type for this board; returns (path, {bundle: (nets, n_wires, type)})"""
    name, key = BOARDS[board]
    f = ROOT / "data/trunks-e478" / (key + ".json")
    plan = json.load(open(f))
    info = {}
    for (ra, rb), ty in fixmap.items():
        ns = bundle_nets(a, inp, ra, rb)
        info["%s-%s" % (ra, rb)] = dict(nets=ns, wires=sum(1 for s in plan["segments"] if s["net"] in ns and s.get("type") == "fix"),
                                      vias=len(plan.get("vias", [])), type=ty)
    return f, info


def job(x):
    board, arm, bud, tag, seed, fix = x
    from router import e335_lay_search as e5
    t0 = time.time()
    a = e5.ap()
    name = BOARDS[board][0]
    src, inp = e5.board_paths(name)
    wd = ROOT / "runs/builder/e478" / tag / "work" / (arm + "-" + board)
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    env = dict(os.environ, PCB_E190="1", PCB_E329="1", E329_PLAN_DIR=str(ROOT / "data/trunks"), PCB_STAGES="1")
    for k in ("PCB_POUR_GUARD", "E432_FLOOR", "PCB_E464", "E329_TRUNK_TYPE", "E322_TRUNKS", "E477_MIXED"):
        env.pop(k, None)
    row = dict(exp="E478", board=name, arm=arm, budget_s=bud, tag=tag)
    if arm == "B":
        f, info = make_plan(_autopsy(), board, wd / "input.kicad_pcb", fix)
        env.update(E322_TRUNKS=str(f), E329_TRUNK_TYPE="normal", E477_MIXED="1")
        row["fixed"] = info
    out = wd / "routed.kicad_pcb"
    try:
        with open(wd / "log.txt", "w") as lg:
            subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(wd / "input.kicad_pcb"), str(out), str(bud), str(seed)] + L9.FLAGS,
                           cwd=ROOT, env=env, stdout=lg, stderr=subprocess.STDOUT, timeout=bud * 1.3 + 300)
    except Exception as e:
        row["run_err"] = str(e)[:80]
    row["secs"] = round(time.time() - t0, 1)
    if not out.exists():
        return dict(row, status="no_output")
    try:
        des = a._designer(ROOT, "pcbench__" + name) or a._designer(ROOT, name)
        r = a.autopsy(str(out), str(wd / "input.kicad_pcb"), str(des) if des else None)
        row.update(status="ok", opens=r["opens"], classes=r["classes"], vias=r["vias"]["ours"], connections=r["connections"])
        # count-once pair-mm per named bundle (autopsy._side_by_side over consecutive nets, pitch = min pin pitch)
        ap_ = _autopsy()
        bi = ap_.parse_board(wd / "input.kicad_pcb")
        segs = ap_._segs_by_net(ap_.parse_board(out))
        bs = ap_.find_bundles(bi, str(wd / "input.kicad_pcb"), ap_.ratsnest(bi, max_pads=5000))
        row["pair_mm"] = {}
        row["fixed_lane_crossers_open"] = {}
        open_nets = {o["net"] for o in r["list"]}
        for (ra, rb), bd in BUNDLE_BOARD.items():
            if bd != board:
                continue
            g = max([y for y in bs if {y["a"], y["b"]} == {ra, rb}], key=lambda y: len(y["nets"]))
            ns = g["nets"]; pp = min(g["pitch_a"], g["pitch_b"])
            row["pair_mm"]["%s-%s" % (ra, rb)] = round(sum(ap_._side_by_side(segs.get(ns[i]), segs.get(ns[i + 1]), pitch=pp) for i in range(len(ns) - 1)))
            row["fixed_lane_crossers_open"]["%s-%s" % (ra, rb)] = sorted(open_nets - set(ns))[:0] or len(open_nets - set(ns))  # open nets outside the bundle (compare to A)
    except Exception as e:
        row["status"] = "scoreerr:" + str(e)[:80]
    return row


def dry_import(a):
    """apply plan to E477 B's board.dsn (counts), merge it into a copy of the starter board (bus mm + vias)."""
    import math, tempfile
    from router.fr_keepout import trunk_fix
    from router import e335_lay_search as e5
    f = ROOT / "data/trunks-e478/1efb10c525127ea8.json"
    kept = json.load(open(f))
    os.environ["E329_TRUNK_TYPE"] = "normal"
    dsn = (ROOT / "runs/builder/e477/s4/work/B-aleste/fr-work/board.dsn").read_text()
    dsn = dsn[:dsn.index("(wiring")] + "(wiring\n)\n)\n" if "(wiring" in dsn else dsn
    _, info = trunk_fix.apply(dsn, kept)
    src, inp = e5.board_paths(BOARDS["aleste"][0])
    td = Path(tempfile.mkdtemp(prefix="e478-dry-"))
    shutil.copy(inp, td / "b.kicad_pcb")
    r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.trunk_fix", "merge", str(td / "b.kicad_pcb"), str(f)],
                       cwd=ROOT, env=dict(os.environ, E477_MIXED="1"), capture_output=True, text=True)
    bi = a.parse_board(td / "b.kicad_pcb")
    KK = [n for n in bi["nets"] if n.endswith(("/KK0", "/KK1", "/KK2"))]
    ids = {i for i, n in enumerate(bi["nets"]) if n in KK}
    mm = sum(math.dist(t[:2], t[2:4]) for t in bi["tracks"] if t[6] in ids)
    nv = sum(1 for v in bi.get("vias", []) if v[-1] in ids or (len(v) > 3 and v[3] in ids))
    print("dsn apply:", info, "| merge:", r.stdout.strip()[-80:], r.stderr.strip()[-120:], "| bus mm", round(mm, 1), "vias on KK nets", nv, "bus tracks", sum(1 for t in bi["tracks"] if t[6] in ids))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fix", default=DEFAULT_FIX)
    ap.add_argument("--frac", type=float, default=1.0)
    ap.add_argument("--tag", default="s3")
    ap.add_argument("--dry", action="store_true")
    o = ap.parse_args()
    fix = parse_fix(o.fix)
    rec = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]
    jobs = [(b, arm, round(o.frac * rec["pcbench__" + BOARDS[b][0]]["route_s"]), o.tag, 0, fix) for b in BOARDS for arm in ("A", "B")]
    if o.dry:
        a = _autopsy()
        from router import e335_lay_search as e5
        for b in BOARDS:
            src, inp = e5.board_paths(BOARDS[b][0])
            f, info = make_plan(a, b, inp, fix)
            types = {}
            for s in json.load(open(f))["segments"]:
                types[s.get("type", "normal(plan default)")] = types.get(s.get("type", "normal(plan default)"), 0) + 1
            print(b, "plan", f.relative_to(ROOT), "dsn wire types (B):", types, {k: (v["type"], v["wires"], len(v["nets"])) for k, v in info.items()})
        dry_import(a)
        for j in jobs:
            print(j[1], j[0], "budget_s", j[2], "env", "v64 plain (data/trunks, no type)" if j[1] == "A" else "E322_TRUNKS=data/trunks-e478/<key>.json E329_TRUNK_TYPE=normal E477_MIXED=1")
        print("4 jobs in 3 workers; rows ->", ROOT / "runs/builder/e478" / o.tag / "rows.jsonl")
        sys.exit(0)
    d = ROOT / "runs/builder/e478" / o.tag
    d.mkdir(parents=True, exist_ok=True)
    bad = 0
    with Pool(3) as p, open(d / "rows.jsonl", "a") as f:
        for r in p.imap_unordered(job, jobs, chunksize=1):
            f.write(json.dumps(r) + "\n"); f.flush()
            bad += r.get("status") != "ok"
    sys.exit(1 if bad else 0)
