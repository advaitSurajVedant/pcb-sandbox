"""Re-score placement-v4's stored place-v2 routes under the committed e9 scorer (no placing, no routing).
usage: pv4_rescore.py [--runs r1,r2,r3] [--boards a,b] [--workers 6] [--out DIR]   (informational)"""
import argparse
import functools
import json
import os
import shutil
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval import e2e, place_suite, rs_cases  # noqa: E402

os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
ROOT = Path(__file__).resolve().parents[1]
MAN = ROOT / "eval/suites/rs/place-v2-rs/place-v2-rs.json"
STORE = ROOT / "runs/eval/placement-v4-place-v2-e7-{r}/place-v2"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="r1,r2,r3")
    ap.add_argument("--boards")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--out", default=str(ROOT / "runs/builder/placement-v10/step1"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    man, broot = rs_cases.place_view(MAN, place_suite.BOARDS, out / "_boards")
    pin = e2e.pin()
    rows_p, lock = out / "rows.jsonl", threading.Lock()
    done = set()
    if rows_p.exists():
        for ln in rows_p.read_text().splitlines():
            if ln.strip():
                r = json.loads(ln)
                done.add((r["run"], r["board"]))
    jobs = []
    for run in a.runs.split(","):
        stored = {}
        for ln in (Path(str(STORE).format(r=run)) / "rows.jsonl").read_text().splitlines():
            if ln.strip():
                r = json.loads(ln)
                stored[r["board"]] = r
        for bid in man["ids"]:
            if a.boards and bid not in a.boards.split(","):
                continue
            if bid in stored and (run, bid) not in done:
                jobs.append((run, bid, stored[bid]))

    def one(job):
        run, bid, srow = job
        sdir = Path(str(STORE).format(r=run)) / bid
        cfg = {"source": "placer", "boards_root": str(broot), "out": str(out / run), "pin": pin, "cmd": None,
               "placer_cap_s": place_suite.PLACER_CAP_S, "placer_tree": None, "w1": bool(man.get("w1")),
               "rs": True}
        work = out / run / bid
        work.mkdir(parents=True, exist_ok=True)

        def stored_place(src, w, tree, cmd, cap):
            p = sdir / "place" / "placed.kicad_pcb"
            if not p.is_file():
                return {"placed": None, "status": "missing", "wall_s": 0}
            dst = Path(w) / "placed.kicad_pcb"
            shutil.copyfile(p, dst)
            for ext in (".kicad_pro", ".kicad_prl"):
                if p.with_suffix(ext).exists():
                    shutil.copyfile(p.with_suffix(ext), dst.with_suffix(ext))
            return {"placed": dst, "status": "stored", "wall_s": 0}

        def stored_route(placed, w, pin_):
            rr = sdir / "routed.kicad_pcb"
            rt = srow.get("router") or {}
            if rt.get("status") != "ok" or not rr.is_file():
                return {"status": rt.get("status") or "missing", "wall_s": rt.get("wall_s"), "routed": None}
            dst = Path(w) / "routed.kicad_pcb"
            shutil.copyfile(rr, dst)
            return {"status": "ok", "wall_s": rt.get("wall_s"), "routed": dst, "tree": "stored"}

        row = place_suite.one_board(bid, cfg, score_fn=functools.partial(e2e.score, route_fn=stored_route),
                                    place_fn=stored_place)
        row["run"] = run
        with lock, open(rows_p, "a") as f:
            f.write(json.dumps(row) + "\n")

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        list(ex.map(one, jobs))
    print(json.dumps({"scored_now": len(jobs), "rows": str(rows_p)}))


if __name__ == "__main__":
    main()
