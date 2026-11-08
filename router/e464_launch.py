"""E464 screen: v63 plain vs v63 + PCB_E464=1 (floor from the board's own rule) on the two boards whose floor it lowers.
usage: tools/gpu-run e464 uv run python router/e464_launch.py [--frac 1.0] [--max-par N] [--tag s2] [--dry]
Boards (runs/builder/e464/floors.json): P8000 (0.264 -> 0.2), 120-channel (0.264 -> 0.2). Arms: plain, e464. Same job, same load.
Run only at load <=20: cap = min(4, 20 - board processes others run now). Rows: runs/builder/e464/<tag>/rows.jsonl; work: .../work/<arm>/<board>.
Exit 1 if any job has no status ok."""
import argparse, json, os, shutil, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e429_launch as L9
from router.e429_e413_launch import others_running

BOARDS = ["P8000_WDC_Emulator_P8000_WDC_Emulator", "kitspace_120-channel-test-board"]
ARMS = ("plain", "e464")


def job(x):
    b, bud, tag, seed, arm = x
    from router import e335_lay_search as e5
    t0 = time.time()
    a = e5.ap()
    src, inp = e5.board_paths(b)
    wd = ROOT / "runs/builder/e464" / tag / "work" / arm / b
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    env = dict(os.environ, PCB_E190="1", PCB_E329="1", E329_PLAN_DIR=str(ROOT / "data/trunks"), PCB_STAGES="1")
    for k in ("PCB_POUR_GUARD", "E432_FLOOR", "PCB_E464"):
        env.pop(k, None)
    if arm == "e464":
        env["PCB_E464"] = "1"
    row = dict(exp="E464", board=b, arm=arm, budget_s=bud, tag=tag)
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
        des = a._designer(ROOT, "pcbench__" + b) or a._designer(ROOT, b)
        r = a.autopsy(str(out), str(wd / "input.kicad_pcb"), str(des) if des else None)
        row.update(status="ok", opens=r["opens"], classes=r["classes"], vias=r["vias"]["ours"], connections=r["connections"])
    except Exception as e:
        row["status"] = "scoreerr:" + str(e)[:80]
    return row


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--frac", type=float, default=1.0)
    ap.add_argument("--max-par", type=int, default=0)
    ap.add_argument("--tag", default="s2")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    rec = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]
    jobs = [(b, round(a.frac * rec["pcbench__" + b]["route_s"]), a.tag, 0, arm) for b in BOARDS for arm in ARMS]
    cap = a.max_par or max(1, min(len(jobs), 20 - others_running()))
    if a.dry:
        print(f"{len(jobs)} board jobs, cap {cap} (others running {others_running()})")
        for j in jobs:
            print(j[4], j[0], "budget_s", j[1], "env", "PCB_E464=1" if j[4] == "e464" else "-")
        sys.exit(0)
    d = ROOT / "runs/builder/e464" / a.tag
    d.mkdir(parents=True, exist_ok=True)
    bad = 0
    with Pool(cap) as p, open(d / "rows.jsonl", "a") as f:
        for r in p.imap_unordered(job, jobs, chunksize=1):
            f.write(json.dumps(r) + "\n"); f.flush()
            bad += r.get("status") != "ok"
    sys.exit(1 if bad else 0)
