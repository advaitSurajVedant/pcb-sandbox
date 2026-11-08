"""E413 launcher: v63 with PCB_NECK_WALLED=scoped (arm on) vs 0 (arm off) on ExG, pwm-2420-lus, mppt-2420-hc (control) at the full v63 budget.
usage: tools/gpu-run e413 uv run python router/e413_launch.py --tag r1 [--boards exg,pwm,mppt] [--arms on,off] [--frac 1.0]
One job per board and arm, all parallel. Rows (arm=on|off): runs/builder/e413/<tag>/rows.jsonl; work: .../work/<arm>-<board>.
Run it 3 times (r1, r2, r3). v63 env as in e429_launch (PCB_E190, PCB_E329 trunks)."""
import argparse, json, os, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SHORT = {"exg": "OpenHardwareExG_Shield_OpenHardwareExG_Shield", "pwm": "pwm-2420-lus_pwm-2420-lus",
         "mppt": "mppt-2420-hc_mppt-2420-hc"}
FLAGS = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]


def job(x):
    b, bud, tag, seed, arm = x
    from router import e335_lay_search as e5
    t0 = time.time()
    a = e5.ap()
    src, inp = e5.board_paths(b)
    wd = ROOT / "runs/builder/e413" / tag / "work" / (arm + "-" + b)
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    env = dict(os.environ, PCB_E190="1", PCB_E329="1", E329_PLAN_DIR=str(ROOT / "data/trunks"), PCB_STAGES="1",
               PCB_NECK_WALLED="scoped" if arm == "on" else "0")
    row = dict(exp="E413", board=b, budget_s=bud, tag=tag, arm=arm)
    out = wd / "routed.kicad_pcb"
    try:
        with open(wd / "log.txt", "w") as lg:
            subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(wd / "input.kicad_pcb"), str(out), str(bud), str(seed)] + FLAGS,
                           cwd=ROOT, env=env, stdout=lg, stderr=subprocess.STDOUT, timeout=bud * 1.3 + 300)
    except Exception as e:
        row["run_err"] = str(e)[:80]
    row["secs"] = round(time.time() - t0, 1)
    if not out.exists():
        return dict(row, status="no_output")
    try:
        des = a._designer(ROOT, "pcbench__" + b) or a._designer(ROOT, b)
        r = a.autopsy(str(out), str(wd / "input.kicad_pcb"), str(des) if des else None)
        row.update(status="ok", opens=r["opens"], classes=r["classes"], vias=r["vias"]["ours"], connections=r["connections"])
    except Exception as e:
        row.setdefault("status", "scoreerr:" + str(e)[:80])
    return row


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--boards", default=",".join(SHORT))
    ap.add_argument("--arms", default="on,off")
    ap.add_argument("--frac", type=float, default=1.0)
    ap.add_argument("--tag", default="r1")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    rec = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]
    jobs = [(SHORT[k], round(a.frac * rec["pcbench__" + SHORT[k]]["route_s"]), a.tag, a.seed, arm)
            for k in a.boards.split(",") for arm in a.arms.split(",")]
    d = ROOT / "runs/builder/e413" / a.tag
    d.mkdir(parents=True, exist_ok=True)
    with Pool(len(jobs)) as p, open(d / "rows.jsonl", "a") as f:
        for r in p.imap_unordered(job, jobs):
            f.write(json.dumps(r) + "\n"); f.flush()
