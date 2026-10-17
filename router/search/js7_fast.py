"""pcb-auu0 step 2 fast loop (informational): joint-search-v5 command (budget 300 s, --v4 --wide), side on = plus
--open-moves, side off = unchanged (the Referee's stored js-v5 r1 and r2 rows are the usual OFF); the final placement
is routed by the pin-v34 spec (as place_suite does). Targets: the 3 early-finishing boards; controls: 5 boards clean
in js-v5 r1 and r2.
usage: js7_fast.py OUTDIR RUN --side on|off [--boards a,b|targets|controls|all] [--jobs 2]
Resumes from OUTDIR/<side>/RUN/rows.jsonl. Rows also carry the open_moves step of the placer log. Prints one JSON line."""
import argparse
import json
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R))
from eval import e2e, place_suite, rs_cases  # noqa: E402

TARGETS = ["LED_port-status_LED_port-status","LiPoSensor_lipo_sensor", "bypass_crossmix_bypass_crossmix"]
CONTROLS = ["ThinkerShield_ThinkerShield", "bee-light-measurement-matrix_bee-light-measurement-matrix",
            "fan_controller_fan_controller", "ESP07-Breakout_ESP07-Breakout", "Mini-Ultra-8-MHz_RS-MINI-ULTRA-8M"]
CMD = ["uv", "run", "python", "-m", "router.search.place_search", "INPUT.kicad_pcb", "FIXED.json", "OUT.kicad_pcb",
       "--budget-s", "300", "--v4", "--wide"]
PIN = R / "runs/referee/pcb-it1r/pin_v34.json"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("run")
    ap.add_argument("--side", choices=["on", "off"], required=True)
    ap.add_argument("--boards", default="all")
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args()
    os.sched_setaffinity(0, {*range(0, 8), *range(16, 24)} & os.sched_getaffinity(0))
    ids = (TARGETS + CONTROLS if a.boards == "all" else TARGETS if a.boards == "targets"
           else CONTROLS if a.boards == "controls" else a.boards.split(","))
    cmd = CMD + (["--open-moves"] if a.side == "on" else [])
    pin = place_suite.load_pin_spec(PIN)
    out = Path(a.out) / a.side / a.run
    out.mkdir(parents=True, exist_ok=True)
    rows_p = out / "rows.jsonl"
    done = {json.loads(x)["board"] for x in rows_p.read_text().splitlines()} if rows_p.exists() else set()
    _, root = rs_cases.place_view(R / "eval/suites/rs/place-v2-rs/place-v2-rs.json", R / "data/boards/placement")
    e2e.warm_tree(e2e.tree(pin["commit"], pin.get("eval_commit")))
    lock = threading.Lock()
    cfg = {"source": "placer", "boards_root": str(root), "out": str(out / "w"), "pin": pin,
           "cmd": cmd, "placer_cap_s": 330.0, "placer_tree": str(R), "w1": False, "rs": True}

    def work(bid):
        res = place_suite.one_board(bid, cfg)
        t, d = res.get("tiers") or {}, (res.get("tiers") or {}).get("detail") or {}
        rj = d.get("required_joins") or {}
        om = None
        try:   # the placer's own log line (last JSON line of placer.log) names the open-moves step
            lg = next((out / "w").rglob(f"{bid}/**/placer.log"), None)
            om = json.loads(lg.read_text().strip().splitlines()[-1]).get("open_moves") if lg else None
        except Exception:
            om = "log?"
        row = {"board": bid, "p0": res.get("P0_ok"), "clean": bool(t.get("clean_pass")),
               "open": (rj["suite_nets"] - rj.get("made", 0)) if rj.get("suite_nets") is not None else None,
               "t0": t.get("T0_integrity_ok"), "placer_s": (res.get("placer") or {}).get("wall_s"),
               "route_s": t.get("T5_runtime_s"), "open_moves": om}
        with lock, open(rows_p, "a") as f:
            f.write(json.dumps(row) + "\n")

    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(work, [b for b in ids if b not in done]))
    rows = [json.loads(x) for x in rows_p.read_text().splitlines()]
    print(json.dumps({"rows": len(rows), "clean": [r["board"][:14] for r in rows if r["clean"]]}))


main()
