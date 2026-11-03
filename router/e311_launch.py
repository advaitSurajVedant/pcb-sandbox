"""E311: route each of the big-board layouts (runs/builder/e311/layouts.json) with the place-v2 route step of
joint-search-v9 (ROUTER of router/e292_launch.py = Router v40 flags, seed 0), budget = the board's route share in
the v9 scorer run (870-2298 s), then label: unconnected_legal (evaluator e14 tiers), autopsy causes, E297 features.

usage: router/e311_launch.py [--dry] [--jobs N] [--out DIR] [--budget-s S]
  --dry: one layout (k=0) of the smallest board (newer-motor-controllers), alone; prints the wall time.
Rows -> <out>/rows.jsonl (board, k, variant, flags of the layout, unconnected_legal, route_s, features, classes, shorts,
drc_errors, status); each routed board kept at <out>/layouts/<board>/<k>/routed.kicad_pcb (autopsy-ready)."""
import argparse
import json
import os
import shutil
import signal
import subprocess
import time
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from router.e292_launch import ROUTER, SIDE  # noqa: E402


def run(cmd, log, limit_s):
    """Like e292_launch.run, but the child gets its own process group and the whole group is killed on timeout."""
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    t0 = time.time()
    with open(log, "w") as f:
        p = subprocess.Popen(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, env=env, start_new_session=True)
        try:
            p.wait(timeout=limit_s)
            st = "ok" if p.returncode == 0 else "exit %d" % p.returncode
        except subprocess.TimeoutExpired:
            st = "timeout"
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            p.wait()
    return st, round(time.time() - t0, 1)


def log_elapsed(d):
    try:
        for ln in reversed((d / "router.log").read_text().splitlines()):
            if ln.startswith("{") and "elapsed_s" in ln:
                return json.loads(ln)["elapsed_s"]
    except Exception:
        pass
    return None


def label(row, d, placed, routed):
    for ext in SIDE:
        if (d / ("placed" + ext)).exists() and not (d / ("routed" + ext)).exists():
            shutil.copy(d / ("placed" + ext), d / ("routed" + ext))
    try:
        import autopsy
        from eval import metrics
        from router.search import learned_pick as lp
        t = metrics.tiers(str(d / "input.kicad_pcb"), str(routed))
        a = autopsy.autopsy(str(routed), str(d / "input.kicad_pcb"))
        row.update({"unconnected_legal": t["detail"]["unconnected_legal"], "required": t["detail"]["required"],
                    "shorts": t["T1_shorts"], "drc_errors": t["T3_drc_errors"], "T0": t["T0_integrity_ok"],
                    "classes": a.get("classes"), "vias": (a.get("vias") or {}).get("ours"),
                    "features": lp.features(placed)})
        row["status"] = "ok"
    except Exception as e:
        row["status"] = "label failed: %s" % str(e)[:120]
    return row

SRC = ROOT / "runs/builder/e311"


def one(job, relabel=False):
    board, lay, out, budget = job
    k = lay["k"]
    d = out / "layouts" / board / str(k)
    d.mkdir(parents=True, exist_ok=True)
    s = SRC / "layouts" / board / str(k)
    for f in s.iterdir():
        if f.is_file() and not (d / f.name).exists():
            shutil.copy(f, d / f.name)
    placed, routed = d / "placed.kicad_pcb", d / "routed.kicad_pcb"
    b = budget or lay["route_budget_s"]
    row = {"board": board, "k": k, "variant": lay["variant"], "v9_pick": lay["v9_pick"], "wl_pick": lay["wl_pick"],
           "hpwl_mm": lay["hpwl"], "budget_s": b, "status": None}
    rj = d / "row.json"
    if rj.is_file():
        try:
            old = json.loads(rj.read_text())
            if old.get("status") == "ok":
                return old
        except Exception:
            pass
    if relabel:  # no routing: only dirs whose routed board is newer than the placed one
        if not routed.is_file() or routed.stat().st_mtime < placed.stat().st_mtime:
            return None
        row["route_s"] = log_elapsed(d)
        label(row, d, placed, routed)
    else:
        cmd = [a.replace("{i}", str(placed)).replace("{o}", str(routed)).replace("{b}", "%g" % b) for a in ROUTER]
        st, secs = run(cmd, d / "router.log", 2 * b + 600)  # e182_both runs two arms one after the other
        row["route_s"] = secs
        if routed.is_file() and routed.stat().st_mtime >= placed.stat().st_mtime:
            label(row, d, placed, routed)  # label even after a timeout when a routed board exists
            if st != "ok" and row["status"] == "ok":
                row["note"] = "route " + st
        else:
            row["status"] = "route " + st
    (d / "row.json").write_text(json.dumps(row))
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--relabel", action="store_true")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--out", default=None)
    ap.add_argument("--budget-s", type=float, default=None)
    a = ap.parse_args()
    lays = json.loads((SRC / "layouts.json").read_text())
    out = Path(a.out) if a.out else SRC / ("dry" if a.dry else "full")
    out.mkdir(parents=True, exist_ok=True)
    jobs = []
    if a.dry:
        b = "newer-motor-controllers_stm32f407riser"
        jobs = [(b, lays[b]["layouts"][0], out, a.budget_s)]
    else:  # interleave boards so the long ones do not start together
        n = max(len(v["layouts"]) for v in lays.values())
        for i in range(n):
            for b, v in lays.items():
                if i < len(v["layouts"]):
                    jobs.append((b, v["layouts"][i], out, a.budget_s))
    with ThreadPoolExecutor(max_workers=1 if a.dry else a.jobs) as ex, open(out / "rows.jsonl", "w") as f:
        for r in ex.map(lambda j: one(j, a.relabel), jobs):
            if r is None:
                continue
            f.write(json.dumps(r) + "\n")
            f.flush()
            print(json.dumps({k: r.get(k) for k in ("board", "k", "status", "route_s", "unconnected_legal")}), flush=True)
    if a.relabel:  # rows.jsonl = every row.json on disk (relabelled and earlier ok ones)
        rs = [json.loads(q.read_text()) for q in sorted(out.glob("layouts/*/*/row.json"))]
        (out / "rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rs))


if __name__ == "__main__":
    main()
