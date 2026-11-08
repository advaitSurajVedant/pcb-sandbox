"""E436 same-job control: 6 runs started together, so load hits plain v63 and its arm alike. Nothing here changes the router.
usage: tools/gpu-run e436ctl uv run python router/e436_control_launch.py [--frac 1.0] [--seed 0] [--tag c1] [--dry]
Runs (board, arm): P8000 plain / P8000 pour guard (PCB_POUR_GUARD=1, E429); 120-channel plain / 120-channel floor
(E432_FLOOR=0.23, E433); OpenHardwareExG plain / OpenHardwareExG neck (PCB_NECK_WALLED=scoped, E413).
Plain = v63 env (PCB_E190, PCB_E329 trunks, PCB_STAGES=1) with the three arm variables removed. Same flags and budgets as v63.
Rows: runs/builder/e436/<tag>/rows.jsonl; work: .../work/<arm>-<board>. Per row: opens by cause, vias, secs/budget, FR stage 1
wall s and CPU s and unrouted count, loadavg at start and end, DRC solder_mask_bridge count (120-channel and ExG only).
Prints argv and env of every run at start. Exit 1 if a run has no status ok."""
import argparse, json, os, re, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e429_launch as L9, e413_launch as L3

FLAGS = L9.FLAGS
BOARDS = {"p8000": L9.SHORT["p8000"], "ch120": "kitspace_120-channel-test-board", "exg": L3.SHORT["exg"]}
ARMS = {"p8000": ("PCB_POUR_GUARD", "1"), "ch120": ("E432_FLOOR", "0.23"), "exg": ("PCB_NECK_WALLED", "scoped")}
ARM_VARS = ("PCB_POUR_GUARD", "E432_FLOOR", "PCB_NECK_WALLED")
DRC_ON = ("ch120", "exg")
FR1 = re.compile(r"completed in ([\d.]+) seconds, final score: [\d.]+ \((\d+) unrouted and (\d+) violations\), using ([\d.]+) total CPU")


def make_env(key, arm):
    env = dict(os.environ, PCB_E190="1", PCB_E329="1", E329_PLAN_DIR=str(ROOT / "data/trunks"), PCB_STAGES="1")
    for v in ARM_VARS:
        env.pop(v, None)
    if arm == "arm":
        env[ARMS[key][0]] = ARMS[key][1]
    return env


def argv_of(wd, out, bud, seed):
    return ["uv", "run", "python", "-m", "router.fr_keepout", str(wd / "input.kicad_pcb"), str(out), str(bud), str(seed)] + FLAGS


def fr1(wd):
    """First (stage 1) Freerouting run: wall s, unrouted, CPU s, from fr-work/freerouting.log."""
    f = wd / "fr-work" / "freerouting.log"
    if not f.exists():
        return {}
    for ln in f.read_text(errors="replace").splitlines():
        m = FR1.search(ln)
        if m and "Optimization" not in ln:
            return dict(fr1_wall_s=float(m[1]), fr1_unrouted=int(m[2]), fr1_cpu_s=float(m[4]))
    return {}


def job(x):
    key, arm, bud, tag, seed = x
    from router import e335_lay_search as e5
    b = BOARDS[key]
    t0 = time.time()
    a = e5.ap()
    src, inp = e5.board_paths(b)
    wd = ROOT / "runs/builder/e436" / tag / "work" / (arm + "-" + b)
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    env = make_env(key, arm)
    out = wd / "routed.kicad_pcb"
    argv = argv_of(wd, out, bud, seed)
    row = dict(exp="E436", board=b, arm=arm, budget_s=bud, tag=tag, seed=seed, load_start=list(os.getloadavg()))
    print("RUN", key, arm, "argv:", " ".join(argv), "env:", {v: env.get(v) for v in ("PCB_E190", "PCB_E329", "PCB_STAGES") + ARM_VARS}, flush=True)
    try:
        with open(wd / "log.txt", "w") as lg:
            subprocess.run(argv, cwd=ROOT, env=env, stdout=lg, stderr=subprocess.STDOUT, timeout=bud * 1.3 + 300)
    except Exception as e:
        row["run_err"] = str(e)[:80]
    row["secs"] = round(time.time() - t0, 1)
    row["secs_over_budget"] = round(row["secs"] / bud, 3)
    row["load_end"] = list(os.getloadavg())
    row.update(fr1(wd))
    if not out.exists():
        return dict(row, status="no_output")
    try:
        des = a._designer(ROOT, "pcbench__" + b) or a._designer(ROOT, b)
        r = a.autopsy(str(out), str(wd / "input.kicad_pcb"), str(des) if des else None)
        row.update(status="ok", opens=r["opens"], classes=r["classes"], vias=r["vias"]["ours"], connections=r["connections"])
    except Exception as e:
        row["status"] = "scoreerr:" + str(e)[:80]
    if key in DRC_ON:
        try:
            from eval import drc, metrics
            rep = drc.run(out, rules_from=wd / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
            vs = [v for v in (rep["report"].get("violations") or []) if not drc._is_excluded(v)]
            row.update(drc_errors=rep.get("errors"), drc_shorts=rep.get("shorts"),
                       mask_bridge=sum(v.get("type") == "solder_mask_bridge" for v in vs))
        except Exception as e:
            row["drc_err"] = str(e)[:80]
    return row


def run(x):
    r = job(x)
    d = ROOT / "runs/builder/e436" / x[3]
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "rows.jsonl", "a") as f:
        f.write(json.dumps(r) + "\n")
    return r


def build(frac, tag, seed):
    rec = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]
    bud = lambda b: round(frac * rec["pcbench__" + b]["route_s"])
    return [(k, arm, bud(BOARDS[k]), tag, seed) for k in ("p8000", "ch120", "exg") for arm in ("plain", "arm")]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--frac", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--tag", default="c1")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    jobs = build(a.frac, a.tag, a.seed)
    if a.dry:
        for k, arm, bud, tag, seed in jobs:
            e = make_env(k, arm)
            print(k, arm, "budget_s", bud, "argv", " ".join(argv_of(Path("<wd>"), Path("<wd>/routed.kicad_pcb"), bud, seed)),
                  {v: e.get(v) for v in ARM_VARS})
        sys.exit(0)
    bad = 0
    with Pool(len(jobs)) as p:
        for r in p.imap_unordered(run, jobs, chunksize=1):
            bad += r.get("status") != "ok"
            print(json.dumps({k: r.get(k) for k in ("board", "arm", "status", "opens", "fr1_wall_s", "mask_bridge")}), flush=True)
    sys.exit(1 if bad else 0)
