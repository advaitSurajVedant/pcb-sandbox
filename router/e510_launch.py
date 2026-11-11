"""E510 (v63 settings, 3 seeds, plain v ctrl) from the E509 harness; same-job run: --boards karabas|aleste x arms plain, layer (bundle class limited to one layer), ctrl (own class, no limit).
v67 settings (v63 env + PCB_NECK_WALLED=scoped); arms differ only by PCB_E510_MARGIN / PCB_E510_PAD.
usage: tools/gpu-run e510 uv run python router/e510_launch.py [--frac 1.0] [--tag c1] [--dry]
Rows: runs/builder/e510/<tag>/rows.jsonl (opens, classes, vias, DRC errors, shorts)."""
import argparse, json, os, re, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e429_launch as L9, e413_launch as L3

FLAGS = L9.FLAGS
BOARDS = {"aleste": "Aleste-520EX_aleste", "karabas": "karabas-nano_karabas-nano-revB", "pslab": "kitspace_PSLab"}
ARMS = {"plain": {}, "ctrl": {"PCB_E509_MODE": "ctrl"}}
ARM_VARS = ("PCB_E509", "PCB_E509_MODE")
DRC_ON = ()
FR1 = re.compile(r"completed in ([\d.]+) seconds, final score: [\d.]+ \((\d+) unrouted and (\d+) violations\), using ([\d.]+) total CPU")


def make_env(key, arm):
    env = dict(os.environ, PCB_E190="1", PCB_E329="1", E329_PLAN_DIR=str(ROOT / "data/trunks"), PCB_STAGES="1")
    for v in ARM_VARS:
        env.pop(v, None)
    env.pop("PCB_NECK_WALLED", None)
    env.update(ARMS[arm])
    if arm != "plain":
        env["PCB_E509"] = str(ROOT / ("runs/builder/e%s/spec-%s.json" % ("510" if key == "pslab" else "509", key)))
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
    wd = ROOT / "runs/builder/e510" / tag / "work" / (arm + "-s%d-" % seed + b)
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    env = make_env(key, arm)
    out = wd / "routed.kicad_pcb"
    argv = argv_of(wd, out, bud, seed)
    row = dict(exp="E510", board=b, arm=arm, budget_s=bud, tag=tag, seed=seed, load_start=list(os.getloadavg()))
    print("RUN", key, arm, "argv:", " ".join(argv), "env:", {v: env.get(v) for v in ("PCB_E190", "PCB_E329", "PCB_STAGES", "PCB_NECK_WALLED") + ARM_VARS}, flush=True)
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
    d = ROOT / "runs/builder/e510" / x[3]
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "rows.jsonl", "a") as f:
        f.write(json.dumps(r) + "\n")
    return r


def build(frac, tag, seeds):
    rec = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]
    bud = lambda b: round(frac * rec["pcbench__" + b]["route_s"])
    return [(k, arm, bud(BOARDS[k]), tag, seed) for k in ONLY for arm in ARMS for seed in seeds]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--frac", type=float, default=1.0)
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--tag", default="c1")
    ap.add_argument("--boards", default="aleste,karabas,pslab")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    ONLY = a.boards.split(",")
    jobs = build(a.frac, a.tag, [int(x) for x in a.seeds.split(",")])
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
