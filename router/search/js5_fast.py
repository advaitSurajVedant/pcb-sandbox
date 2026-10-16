"""pcb-9tv1 step 2 fast loop (informational): joint-search-v4 (place_search --v4, budget 300 s) then the pinned router
on its placement, scored as eval/place_suite does. usage: js4_step2.py OUTDIR RUN --boards a,b|clean5 [--jobs 4]
Resumes from OUTDIR/RUN/rows.jsonl. Prints one JSON line. Foreground calls only."""
import argparse
import hashlib
import json
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R))
from eval import e2e, place_suite, rs_cases  # noqa: E402

V4 = R / "runs/eval/joint-search-v4-place-v2-rs-e9-r1/place-v2-rs"   # OFF side: the Referee's stored js-v4 r1
TARGETS = ["iCE40-IO_ICE40-IO_Rev_A", "kitspace_Driverino-Shield", "kitspace_USB-C-Screen-Adapter-LDR6023SS"]
CONTROLS = ["ThinkerShield_ThinkerShield", "bee-light-measurement-matrix_bee-light-measurement-matrix",
            "fan_controller_fan_controller"]
CMD = ["uv", "run", "python", "-m", "router.search.place_search", "INPUT.kicad_pcb", "FIXED.json", "OUT.kicad_pcb",
       "--budget-s", "300", "--v4", "--wide"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def v4_rows():
    return [json.loads(x) for x in (V4 / "rows.jsonl").read_text().splitlines() if x.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("run")
    ap.add_argument("--boards", default="targets")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    os.sched_setaffinity(0, {*range(0, 8), *range(16, 24)} & os.sched_getaffinity(0))
    rows4 = v4_rows()
    clean = [r["board"] for r in rows4 if r["P0_ok"] and r["tiers"]["clean_pass"]]
    os.sched_setaffinity(0, {*range(0, 8), *range(16, 24)} & os.sched_getaffinity(0))
    ids = (TARGETS + CONTROLS if a.boards == "all" else TARGETS if a.boards == "targets"
           else CONTROLS if a.boards == "controls" else a.boards.split(","))
    out = Path(a.out) / a.run
    out.mkdir(parents=True, exist_ok=True)
    rows_p = out / "rows.jsonl"
    done = {json.loads(x)["board"] for x in rows_p.read_text().splitlines()} if rows_p.exists() else set()
    _, root = rs_cases.place_view(R / "eval/suites/rs/place-v2-rs/place-v2-rs.json", R / "data/boards/placement")
    e2e.warm_tree(e2e.tree(e2e.INNER_ROUTER["commit"], e2e.INNER_ROUTER.get("eval_commit")))
    lock = threading.Lock()
    v4sha = {r["board"]: (r.get("sha256") or {}).get("placed") for r in rows4}
    cfg = {"source": "placer", "boards_root": str(root), "out": str(out / "w"), "pin": dict(e2e.INNER_ROUTER),
           "cmd": CMD, "placer_cap_s": 330.0, "placer_tree": str(R), "w1": False, "rs": True}

    def work(bid):
        res = place_suite.one_board(bid, cfg)
        t, d = res.get("tiers") or {}, (res.get("tiers") or {}).get("detail") or {}
        rj = d.get("required_joins") or {}
        sh = (res.get("sha256") or {}).get("placed")
        row = {"board": bid, "p0": res.get("P0_ok"), "clean": bool(t.get("clean_pass")),
               "open": (rj["suite_nets"] - rj.get("made", 0)) if rj.get("suite_nets") is not None else None,
               "t0": t.get("T0_integrity_ok"), "same_as_v4": sh == v4sha.get(bid), "v4_clean": bid in clean,
               "placer_s": (res.get("placer") or {}).get("wall_s"), "route_s": t.get("T5_runtime_s")}
        with lock, open(rows_p, "a") as f:
            f.write(json.dumps(row) + "\n")

    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(work, [b for b in ids if b not in done]))
    rows = [json.loads(x) for x in rows_p.read_text().splitlines()]
    print(json.dumps({"rows": len(rows), "clean": [r["board"][:14] for r in rows if r["clean"]]}))


main()
