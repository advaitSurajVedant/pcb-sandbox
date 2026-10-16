"""pcb-9tv1 step 1 (informational): per target board, 4 variant placements routed once by the pinned router.
usage: js4_step1.py OUTDIR [--jobs 2] [--boards a,b] ; resumes from OUTDIR/rows.jsonl. Prints one JSON line."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from eval import e2e, place_suite, rs_cases  # noqa: E402

MAN = R / "eval/suites/place-v2.json"
RS = R / "eval/suites/rs/place-v2-rs"
V4 = R / "runs/eval/placement-v4-place-v2-rs-e9-r1/place-v2-rs"
TARGETS = ["ThinkerShield_ThinkerShield", "bee-light-measurement-matrix_bee-light-measurement-matrix",
           "fan_controller_fan_controller", "iCE40-IO_ICE40-IO_Rev_A", "LiPoSensor_lipo_sensor",
           "NavigationThing_NavigationThing"]
BASE = ["--channel", "1"]
VARIANTS = {  # name -> extra placer flags (v4 = --spread 2)
    "spread0": ["--spread", "0"],
    "spread3": ["--spread", "3"],
    "icm4": ["--spread", "2", "--ic-margin", "4"],
    "lineup_room": ["--spread", "2", "--group-lineup", "--corridor-room"],
}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--boards", default=None)
    a = ap.parse_args()
    os.sched_setaffinity(0, {*range(0, 8), *range(16, 24)} & os.sched_getaffinity(0))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows_p = out / "rows.jsonl"
    done = {(r["board"], r["variant"]) for r in map(json.loads, rows_p.read_text().splitlines())} if rows_p.exists() else set()
    man, root = rs_cases.place_view(R / "eval/suites/rs/place-v2-rs/place-v2-rs.json", R / "data/boards/placement")
    ids = a.boards.split(",") if a.boards else TARGETS
    e2e.warm_tree(e2e.tree(e2e.INNER_ROUTER["commit"], e2e.INNER_ROUTER.get("eval_commit")))
    lock = threading.Lock()
    jobs = [(b, v) for b in ids for v in VARIANTS if (b, v) not in done]

    def work(bv):
        bid, v = bv
        src = root / bid
        v4 = V4 / bid / "place" / "placed.kicad_pcb"
        wd = out / bid / v
        row = {"board": bid, "variant": v, "differs": None, "p0": None}
        pdir = wd / "place"
        pdir.mkdir(parents=True, exist_ok=True)
        placed = pdir / "placed.kicad_pcb"
        cmd = ["uv", "run", "python", "-m", "router.place.placer", str(src / "input.kicad_pcb"), str(src / "fixed.json"),
               str(placed), "--budget-s", "300", *BASE, *VARIANTS[v], "--required", str(src / "input.required.json")]
        r = subprocess.run(cmd, cwd=R, capture_output=True, text=True, timeout=400)
        if r.returncode or not placed.is_file():
            row.update(placer="fail", err=(r.stderr or r.stdout)[-200:])
        else:
            for ext in e2e.CARRY_EXTS:
                s = (src / "input.kicad_pcb").with_suffix(ext)
                if s.exists() and not placed.with_suffix(ext).exists():
                    placed.write_bytes(placed.read_bytes()) if False else __import__("shutil").copyfile(s, placed.with_suffix(ext))
            row["differs"] = (not v4.is_file()) or sha(placed) != sha(v4)
            if row["differs"]:
                cfg = {"source": "placer", "boards_root": str(root), "out": str(out), "pin": dict(e2e.INNER_ROUTER),
                       "cmd": None, "placer_cap_s": 300.0, "placer_tree": None, "w1": False, "rs": True}
                # one_board puts work in out/bid: use per-variant out via cfg["out"]
                cfg["out"] = str(out / "_w" / v)
                res = place_suite.one_board(bid, cfg, place_fn=lambda *x: {"status": "ok", "wall_s": 0, "placed": placed})
                t = res.get("tiers") or {}
                d = t.get("detail") or {}
                rj = d.get("required_joins") or {}
                row.update(p0=res.get("P0_ok"), clean=bool(t.get("clean_pass")),
                           open=(rj["suite_nets"] - rj.get("made", 0)) if rj.get("suite_nets") is not None else d.get("unconnected_legal"),
                           t0=t.get("T0_pass"), route_s=t.get("T5_runtime_s"))
            else:
                row["p0"] = True
        with lock, open(rows_p, "a") as f:
            f.write(json.dumps(row) + "\n")
        return row

    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(work, jobs))
    rows = [json.loads(x) for x in rows_p.read_text().splitlines()]
    print(json.dumps({"rows": len(rows), "clean": [(r["board"][:12], r["variant"]) for r in rows if r.get("clean")]}))


main()
