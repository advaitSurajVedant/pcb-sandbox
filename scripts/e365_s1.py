"""E365 step 1: 20 seeded plan variants + default per board, lay alone. usage: e365_s1.py [--boards a,b,..] [--nvar 20] [--procs 8] [--cap 600] [--pick]
--pick prints the 2 lay boards with most designer mm (from e360 SW1T rows) and exits."""
import sys, json, os, argparse, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e360_lay  # noqa: F401  (sets SW1T arm)
from router import e338_lay_search as m
from multiprocessing import Pool

OUT = ROOT / "runs/builder/e365"
ap_ = argparse.ArgumentParser()
ap_.add_argument("--boards", default="")
ap_.add_argument("--nvar", type=int, default=20)
ap_.add_argument("--procs", type=int, default=8)
ap_.add_argument("--cap", type=int, default=600)
ap_.add_argument("--pick", action="store_true")
o = ap_.parse_args()
if o.pick:
    best = collections.defaultdict(float)
    for l in open(ROOT / "runs/builder/e360/lay/rows.jsonl"):
        r = json.loads(l)
        if r.get("arm") == "SW1T" and r.get("status") == "ok":
            best[r["board"]] = max(best[r["board"]], r["designer_mm"])
    print(sorted(best.items(), key=lambda x: -x[1])[:6])
    sys.exit()
for k in range(0, 100):
    m.ARMS["V%d" % k] = dict(m.ARMS["SW1T"], E365_VAR=str(k)) if k else dict(m.ARMS["SW1T"])
m.OUT = OUT / "work_root"


def run(job):
    n, k = job
    m.OUT = OUT / "work_root"
    r = m.one((n, "V%d" % k, o.cap))
    r["var"] = k
    return r


if __name__ == "__main__":
    m.OUT.mkdir(parents=True, exist_ok=True)
    boards = o.boards.split(",")
    jobs = [(b, k) for b in boards for k in range(0, o.nvar + 1)]
    with Pool(o.procs) as pl, open(OUT / "rows.jsonl", "a") as f:
        for r in pl.imap_unordered(run, jobs):
            f.write(json.dumps(r) + "\n"); f.flush()
    print("done", len(jobs))
