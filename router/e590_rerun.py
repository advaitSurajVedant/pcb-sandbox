"""E590: route-only rerun of stored E589 layouts with PCB_FR_KEEPLOG=1 (Freerouting's stamped logs kept at the call).
usage: e590_rerun.py [--only ARM-SETTING,..] [--boards b1,b2] [--budget-s N (proof run only)]
Rows -> runs/e590/rows.jsonl (resumable; proof runs go to rows_proof.jsonl); per row work dir
runs/e590/out/<board>/<arm>-<setting>/ with frlog/, fr_raw.log, fr_passes.jsonl.
Same route as E589's route_one (same pin, same budget unless --budget-s)."""
import argparse
import json
import os
import shutil
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e589_launch as L  # noqa: E402
from router import passlog  # noqa: E402

OUT = ROOT / "runs/e590"


def watch(tmp, dst, stop, every=1.0):
    """The pinned router runs from a git archive and deletes its temp dir (with freerouting.log) when it ends, so
    copy every freerouting*.log under `tmp` into `dst` once a second (Freerouting stamps each line itself)."""
    while True:
        last = stop.is_set()
        try:
            for lg in tmp.rglob("freerouting*.log"):
                d = dst / lg.relative_to(tmp)
                d.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(lg, d)
        except OSError:
            pass
        if last:
            return
        stop.wait(every)


def route_one(info, budget_s=0.0):
    from eval import e2e
    board = info["board"]
    S = L.V10 / board / "place"
    row10 = next(json.loads(x) for x in open(L.V10 / "rows.jsonl") if json.loads(x)["board"] == board)
    pin = json.load(open(L.PIN_FILE))
    pin = {k: pin[k] for k in e2e.PIN_KEYS}
    pin["budget_s"] = budget_s or row10["budget_s"]["route_s"]
    pin["seed"] = 0
    work = OUT / "out" / board / ("%s-%s%s" % (info["arm"], info["setting"], "-proof" if budget_s else ""))
    placed = e2e.copy_board(ROOT / info["dir"] / "placed.kicad_pcb", work / "in" / "placed.kicad_pcb")
    e2e.input_rules(S / "input.kicad_pcb", placed)
    tmp = OUT / "tmp" / work.name
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    import tempfile
    old_env, old_td = os.environ.get("TMPDIR"), tempfile.tempdir
    os.environ["TMPDIR"] = str(tmp)   # the router's mkdtemp lands here, where the watcher sees it
    tempfile.tempdir = str(tmp)       # tempfile caches its dir: set it too
    stop = threading.Event()
    th = threading.Thread(target=watch, args=(tmp, work / "frlog", stop), daemon=True)
    th.start()
    t0 = time.time()
    (work / "frlog").mkdir(parents=True, exist_ok=True)
    (work / "frlog" / "t0.txt").write_text(repr(t0))
    try:
        row = e2e.score(S / "input.kicad_pcb", S / "fixed.json", placed, work, pin)
    finally:
        stop.set()
        th.join(10)
        shutil.rmtree(tmp, ignore_errors=True)
        tempfile.tempdir = old_td
        if old_env is None:
            os.environ.pop("TMPDIR", None)
        else:
            os.environ["TMPDIR"] = old_env
    t = row.get("tiers") or {}
    d = t.get("detail") or {}
    t0f = work / "frlog" / "t0.txt"
    n = passlog.write(work, float(t0f.read_text()) if t0f.is_file() else t0)
    return {"board": board, "arm": info["arm"], "setting": info["setting"], "opens": d.get("unconnected_legal"),
            "shorts": t.get("T1_shorts"), "route_s": round(time.time() - t0), "budget_s": pin["budget_s"],
            "n_passes": n, "done": time.strftime("%Y-%m-%dT%H:%M:%S")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--boards", default="bobc_matrix_clock")
    ap.add_argument("--budget-s", type=float, default=0.0)
    a = ap.parse_args()
    os.environ["PCB_FR_KEEPLOG"] = "1"
    os.environ["PCB_STAGES"] = "1"
    OUT.mkdir(parents=True, exist_ok=True)
    rows_f = OUT / ("rows_proof.jsonl" if a.budget_s else "rows.jsonl")
    done = {(r["board"], r["arm"], r["setting"]) for r in map(json.loads, open(rows_f))} if rows_f.is_file() else set()
    only = set(filter(None, a.only.split(",")))
    boards = set(a.boards.split(","))
    plan = json.load(open(ROOT / "runs/e589/plan.json"))
    for info in plan["layouts"]:
        key = (info["board"], info["arm"], info["setting"])
        if key in done or not info.get("route") or info["board"] not in boards or (only and "%s-%s" % key[1:] not in only):
            continue
        row = route_one(info, a.budget_s)
        with open(rows_f, "a") as f:
            f.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    main()
