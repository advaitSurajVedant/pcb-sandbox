"""E292: placement spread. 16 legal placements of each of 8 place-v2 boards (that joint-search-v5, e12, leaves unclean),
each routed with Router v40 and labelled. Informational data job, no model.

usage: e292_launch.py [--dry] [--jobs N] [--boards a,b,..] [--n K] [--out DIR]
  --dry : boards = LiPoSensor (small), n = 2, jobs 2 (the dry run)
Per board i: runs/builder/e292/<board>/<i>/{placed,routed}.kicad_pcb (+ sidecars), row.json; all rows in rows.jsonl.
Placements: 0..3 the champion's settings (state0 spread2, spread0, spread3, icm4; the placer has no seed so 'seeds' are
these 4 settings), 4..11 other deterministic placer settings (channel, ic-margin, halo, edge-band, pair-w, sweeps),
12..15 stronger moves (slot-swap = part swaps, group-lineup = turns + slides, corridor-room). Equal placed files
(sha) are routed once; the duplicate row copies the first (dup_of). The designer's placement is not used (the suite
inputs carry no strippable designer board; noted in s1.md).
Router v40 command = router/candidates/fr-keepout.json flags of the e12 pin (e182_both + switches), budget BUDGET_S,
seed 0. Time plan: budget BUDGET_S per route is the same for every placement (one share of the board's budget)."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
E12 = ROOT / "runs/eval/joint-search-v5-place-v2-rs2-e12-pin40-r1/place-v2-rs2"
BOARDS = ["LiPoSensor_lipo_sensor", "avr_frs_shield_avr_frs", "NavigationThing_NavigationThing", "clock_cb2",
          "WeatherSpot_Weather_station_unit", "iCE40-IO_ICE40-IO_Rev_A", "VariableGainAmplifier_AnalogFrontEnd",
          "kitspace_Driverino-Shield"]
BUDGET_S = 260.0       # as the e12 inner route (budget_s of its router.log)
PLACER_S = 120.0
ROUTER = ["uv", "run", "python", "-m", "router.fr_keepout.e182_both", "{i}", "{o}", "{b}", "0", "--grid-net-width",
          "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal", "--dangling-clean",
          "--power-pour-after", "--retry-left"]
SIDE = (".kicad_pro", ".kicad_dru", ".designer.json", ".required.json", ".layout.json")
BASE = ["--channel", "1", "--spread", "2"]
VARIANTS = [  # (name, placer flags)
    ("state0", BASE), ("spread0", ["--channel", "1", "--spread", "0"]), ("spread3", ["--channel", "1", "--spread", "3"]),
    ("icm4", BASE + ["--ic-margin", "4"]),
    ("ch0.7", ["--channel", "0.7", "--spread", "2"]), ("ch1.5", ["--channel", "1.5", "--spread", "2"]),
    ("icm2", BASE + ["--ic-margin", "2"]), ("icm6", BASE + ["--ic-margin", "6"]),
    ("halo0.3", BASE + ["--halo", "0.3"]), ("edge1.5", BASE + ["--edge-band", "1.5"]),
    ("pair2", BASE + ["--pair-w", "2"]), ("sweeps3", BASE + ["--sweeps", "3"]),
    ("slotswap", BASE + ["--slot-swap"]), ("lineup", BASE + ["--group-lineup", "--required", "{req}"]),
    ("corridor", BASE + ["--corridor-room", "--group-lineup", "--required", "{req}"]),
    ("allmoves", BASE + ["--slot-swap", "--group-lineup", "--corridor-room", "--required", "{req}"]),
]


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def run(cmd, log, limit_s):
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    t0 = time.time()
    with open(log, "w") as f:
        try:
            p = subprocess.run(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, env=env, timeout=limit_s)
            st = "ok" if p.returncode == 0 else "exit %d" % p.returncode
        except subprocess.TimeoutExpired:
            st = "timeout"
    return st, round(time.time() - t0, 1)


def proxies(placed: Path) -> dict:
    """HPWL (sum of net pad-bbox half perimeters, mm) and RUDY (wire-demand density on a 1 mm grid; one wire needs
    PITCH mm of width, capacity = PITCH-normalised, shared over the copper layers): peak, and overflow = cells (mm2)
    where the demand is above 1.0."""
    import autopsy
    b = autopsy.parse_board(placed)
    nets = {}
    for p in b["pads"]:
        n = p[7]
        if n in (0, None, "", "0"):
            continue
        nets.setdefault(n, []).append((p[0], p[1]))
    x0, y0, x1, y1 = b["bbox"]
    g = 1.0
    W, H = max(1, int(math.ceil(x1 - x0))), max(1, int(math.ceil(y1 - y0)))
    grid = [[0.0] * W for _ in range(H)]
    nl = max(1, len(b["layers"]))
    pitch = 0.3
    hp = 0.0
    for pts in nets.values():
        if len(pts) < 2:
            continue
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        w, h = max(max(xs) - min(xs), 0.5), max(max(ys) - min(ys), 0.5)
        hp += (max(xs) - min(xs)) + (max(ys) - min(ys))
        d = (w + h) / (w * h) * pitch / nl
        for j in range(max(0, int((min(ys) - y0) // g)), min(H, int((max(ys) - y0) // g) + 1)):
            for i in range(max(0, int((min(xs) - x0) // g)), min(W, int((max(xs) - x0) // g) + 1)):
                grid[j][i] += d
    flat = [v for r in grid for v in r]
    return {"hpwl_mm": round(hp, 1), "rudy_peak": round(max(flat), 3),
            "rudy_overflow": sum(1 for v in flat if v > 1.0), "rudy_over_sum": round(sum(v - 1 for v in flat if v > 1.0), 2)}


def label(placed: Path, routed: Path) -> dict:
    import autopsy
    from eval import metrics
    a = autopsy.autopsy(str(routed), str(placed))
    t = metrics.tiers(str(placed), str(routed))
    return {"opens": a["opens"] if isinstance(a.get("opens"), int) else len(a.get("opens") or []), "classes": a.get("classes"), "shorts": t["T1_shorts"],
            "drc_errors": t["T3_drc_errors"], "T0": t["T0_integrity_ok"], "T2": t["T2_legal_completion"],
            "clean": t.get("clean_pass"), "vias": (a.get("vias") or {}).get("ours")}


def one(job):
    board, i, out, first = job
    name, flags = VARIANTS[i]
    d = out / board / str(i)
    d.mkdir(parents=True, exist_ok=True)
    src = E12 / board / "place"
    for f in src.iterdir():
        if f.name.startswith("input.") or f.name == "fixed.json":
            shutil.copy(f, d / f.name)
    row = {"board": board, "i": i, "variant": name, "flags": flags, "status": None}
    req = str(d / "input.required.json")
    cmd = [sys.executable, "-m", "router.place.placer", str(d / "input.kicad_pcb"), str(d / "fixed.json"),
           str(d / "placed.kicad_pcb"), "--budget-s", "%g" % PLACER_S] + [a.replace("{req}", req) for a in flags]
    st, s = run(cmd, d / "placer.log", PLACER_S + 30)
    row["place_s"] = s
    placed = d / "placed.kicad_pcb"
    if st != "ok" or not placed.is_file():
        row["status"] = "place " + st
        (d / "row.json").write_text(json.dumps(row))
        return row
    for ext in SIDE:  # sidecars as the placer wrote them, else the input's
        if not (d / ("placed" + ext)).exists() and (d / ("input" + ext)).exists():
            shutil.copy(d / ("input" + ext), d / ("placed" + ext))
    row["sha"] = sha(placed)
    from router.search.place_search import p0_ok
    row["P0"] = p0_ok(d / "input.kicad_pcb", placed, d / "fixed.json")
    row.update(proxies(placed))
    if not row["P0"]:
        row["status"] = "illegal"
        (d / "row.json").write_text(json.dumps(row))
        return row
    with first[0]:  # duplicates: route once
        if row["sha"] in first[1]:
            row["status"] = "dup"
            row["dup_of"] = first[1][row["sha"]]
            (d / "row.json").write_text(json.dumps(row))
            return row
        first[1][row["sha"]] = i
    routed = d / "routed.kicad_pcb"
    cmd = [a.replace("{i}", str(placed)).replace("{o}", str(routed)).replace("{b}", "%g" % BUDGET_S) for a in ROUTER]
    st, s = run(cmd, d / "router.log", BUDGET_S + 300)
    row["route_s"] = s
    if st != "ok" or not routed.is_file():
        row["status"] = "route " + st
    else:
        for ext in SIDE:  # the scorer keeps the input's rules beside the output
            if (d / ("placed" + ext)).exists() and not (d / ("routed" + ext)).exists():
                shutil.copy(d / ("placed" + ext), d / ("routed" + ext))
        try:
            row.update(label(placed, routed))
            row["status"] = "ok"
        except Exception as e:
            row["status"] = "label failed: %s" % str(e)[:120]
    (d / "row.json").write_text(json.dumps(row))
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--boards", default=None)
    ap.add_argument("--n", type=int, default=16)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    boards = a.boards.split(",") if a.boards else (BOARDS[:1] if a.dry else BOARDS)
    n = 2 if a.dry else a.n
    out = Path(a.out) if a.out else ROOT / "runs/builder/e292" / ("dry" if a.dry else "full")
    out.mkdir(parents=True, exist_ok=True)
    import threading
    state = {b: (threading.Lock(), {}) for b in boards}
    # interleave so slow variants of one board do not all start at once
    jobs = [(b, i, out, state[b]) for i in range(n) for b in boards]
    rows = []
    with ThreadPoolExecutor(max_workers=2 if a.dry else a.jobs) as ex, open(out / "rows.jsonl", "w") as f:
        for r in ex.map(one, jobs):
            rows.append(r)
            f.write(json.dumps(r) + "\n")
            f.flush()
    print(json.dumps({"rows": len(rows), "ok": sum(r["status"] == "ok" for r in rows),
                      "dup": sum(r["status"] == "dup" for r in rows)}))


if __name__ == "__main__":
    main()
