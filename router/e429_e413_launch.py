"""Combined launcher: E429 (v63 + pour guard, tags r1 r2 r3, 4 boards each) and E413 (--arms on, tag s3, 3 boards) in one job.
usage: tools/gpu-run e429e413 uv run python router/e429_e413_launch.py [--frac 1.0] [--max-par N] [--dry]
15 board jobs at the full v63 budget, one pool. Order (so the cap never starves the first results): E413 on, E429 r1, r2, r3.
Cap = min(15, 30 - board processes other jobs run now); --max-par overrides. Rows go where each launcher's own docstring says:
runs/builder/e429/<tag>/rows.jsonl and runs/builder/e413/s3/rows.jsonl. Exit 1 if any job has no status ok."""
import argparse, json, os, subprocess, sys
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e429_launch as L9, e413_launch as L3

TOTAL_CAP = 30


def others_running():
    """Board processes (fr_keepout) already on the box, from other jobs."""
    try:
        out = subprocess.run(["ps", "-eo", "args"], capture_output=True, text=True, timeout=20).stdout
        return sum(1 for ln in out.splitlines() if "router.fr_keepout" in ln)
    except Exception:
        return 0


def run(x):
    kind, args = x
    r = (L9.job if kind == "e429" else L3.job)(args)
    d = ROOT / "runs/builder" / kind / args[2]
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "rows.jsonl", "a") as f:
        f.write(json.dumps(r) + "\n")
    return r


def build(frac):
    rec = json.load(open(ROOT / "eval/budget_records/dev-v2-rs2-e14.json"))["boards"]
    bud = lambda b: round(frac * rec["pcbench__" + b]["route_s"])
    jobs = [("e413", (L3.SHORT[k], bud(L3.SHORT[k]), "s3", 0, "on")) for k in L3.SHORT]
    for tag in ("r1", "r2", "r3"):
        jobs += [("e429", (L9.SHORT[k], bud(L9.SHORT[k]), tag, 0)) for k in L9.SHORT]
    return jobs


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--frac", type=float, default=1.0)
    ap.add_argument("--max-par", type=int, default=0)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    jobs = build(a.frac)
    cap = a.max_par or max(1, min(len(jobs), TOTAL_CAP - others_running()))
    if a.dry:
        print(f"{len(jobs)} board jobs, parallel cap {cap} (others running {others_running()})")
        for k, x in jobs:
            print(k, x[2], x[0], "budget_s", x[1], *(["arm", x[4]] if k == "e413" else []))
        sys.exit(0)
    bad = 0
    with Pool(cap) as p:
        for r in p.imap_unordered(run, jobs, chunksize=1):
            bad += r.get("status") != "ok"
            print(json.dumps({k: r.get(k) for k in ("exp", "board", "tag", "status", "opens")}), flush=True)
    sys.exit(1 if bad else 0)
