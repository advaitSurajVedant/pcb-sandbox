"""pcb-rk3p item 2 [measure, informational]: fr-keepout-v24's switch --grid-net-width, OFF against ON, one route a side.
  v24_trial.py prepare            rule files (preview's class widths + the designer's board minimum), folders off/ on/
  v24_trial.py route              route every missing side (resumable; 300 s budget, seed 0; foreground only, no new route starts 200 s after the call began)
  v24_trial.py report             runs/builder/v24-trial/{table.tsv,summary.json}
Words (fixed before the data): FIXED / FIXED-COSTS / NOT-FIXED, read on the ON side over the 9 boards (task text).
"""
from __future__ import annotations

import csv
import json
import os
import shutil
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, os.getcwd())

OUT = Path("runs/builder/v24-trial")
PREV = Path("runs/builder/pv2-4c-preview")
LIMITS = Path("runs/referee/pcb-bwt0/limits.tsv")
BOARDS = ["FlashProgrammer_flash_programmer", "NavigationThing_NavigationThing",
          "TMC261-stepstick_TMC261-stepstick-v1.1", "WeatherSpot_Weather_station_unit", "avr_frs_shield_avr_frs",
          "clock_cb2", "iCE40-IO_ICE40-IO_Rev_A", "phone_rtty_interface_phone_rtty_rev_b", "wavegen_wavegen-alt"]
SIDES = {"off": [], "on": ["--grid-net-width"]}
CPUS = "8-15,24-31"
TOL = 0.001


def read_limits(board: str) -> tuple[dict, float]:
    nets, bmin = {}, None
    with open(LIMITS, newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if r["suite"] == "place-v2" and r["board"] == board:
                nets[r["net"]] = float(r["limit_net"])
                bmin = float(r["limit_board"])
    return nets, bmin


def prepare():
    for b in BOARDS:
        nets, bmin = read_limits(b)
        pro = json.loads((PREV / b / "placed.kicad_pro").read_text())
        rules = pro.setdefault("board", {}).setdefault("design_settings", {}).setdefault("rules", {})
        rules["min_track_width"] = bmin
        for side in SIDES:
            d = OUT / b / side
            d.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(PREV / b / "placed.kicad_pcb", d / "placed.kicad_pcb")
            (d / "placed.kicad_pro").write_text(json.dumps(pro, indent=2) + "\n")
        (OUT / b / "limits.json").write_text(json.dumps({"nets": nets, "board_min": bmin}, indent=1, sort_keys=True))
    print(json.dumps({"prepared": len(BOARDS)}))


def route():
    start = time.monotonic()
    n = 0
    for b in BOARDS:
        for side, extra in SIDES.items():
            d = OUT / b / side
            if (d / "routed.kicad_pcb").exists() or not (d / "placed.kicad_pcb").exists():
                continue
            if time.monotonic() - start > 200:
                continue
            log = open(d / "router.log", "w")
            log.write(f"loadavg before route: {Path('/proc/loadavg').read_text().strip()}\n")
            log.flush()
            t0 = time.monotonic()
            p = subprocess.Popen(["taskset", "-c", CPUS, "uv", "run", "python", "-m", "router.fr_keepout",
                                  str(d / "placed.kicad_pcb"), str(d / "routed.kicad_pcb"), "300", "0"] + extra,
                                 stdout=log, stderr=subprocess.STDOUT)
            try:
                p.wait(timeout=360)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
            (d / "route.json").write_text(json.dumps({"wall_s": round(time.monotonic() - t0, 1), "rc": p.returncode}))
            n += 1
            print(b, side, p.returncode, flush=True)
    left = sum(1 for b in BOARDS for sd in SIDES if not (OUT / b / sd / "routed.kicad_pcb").exists())
    print(json.dumps({"routed_now": n, "left": left}))


def closed(placed: Path, routed: Path, th: dict, work: Path) -> tuple[int, int, int]:
    """connections closed (required - open) after deleting pieces below `th`; also returns required and removed."""
    from eval import metrics
    pr = work / "pruned.kicad_pcb"
    tj = work / "th.json"
    tj.write_text(json.dumps(th))
    p = subprocess.run(["/usr/bin/python3", str(HERE / "v24_prune.py"), str(routed), str(pr), str(tj)],
                       capture_output=True, text=True)
    rf = Path(str(pr) + ".removed.json")
    removed = json.loads(rf.read_text())["removed"]  # the result goes to a file: pcbnew's leak messages garble stdout
    t = metrics.tiers(str(placed), str(pr))
    req, opn = t["detail"].get("required"), t["detail"].get("unconnected_legal")
    return req - opn, req, removed


def analyse(b: str, side: str, rows: list):
    import thin_pieces_place_v2 as tp
    d = OUT / b / side
    lim = json.loads((OUT / b / "limits.json").read_text())
    nets, bmin = lim["nets"], lim["board_min"]
    routed, placed = d / "routed.kicad_pcb", d / "placed.kicad_pcb"
    per = defaultdict(list)
    for net, w, ln, fp in tp.pieces(routed):
        per[net].append((w, ln, fp))
    fw = d / "fr-work"
    first = tp.fps(fw / "input.kicad_pcb")
    rer = set()
    for p in sorted(fw.glob("p2-out-*.kicad_pcb")):
        rer |= tp.fps(p)
    fbn = tp.fallback_nets(tp.log_info(d))
    thin_b, thin_a = Counter(), Counter()
    nets_b, nets_a = set(), set()
    for net, ps in per.items():
        lim_n = nets.get(net, bmin)
        for w, ln, fp in ps:
            st = tp.stage_of(fp, first, rer, net, fbn)
            if w < lim_n - TOL:
                thin_b[st] += 1
                nets_b.add(net)
            if w < bmin - TOL:
                thin_a[st] += 1
                nets_a.add(net)
    c1b, req, r1b = closed(placed, routed, {**nets, "*": bmin}, d)
    c1a, _, r1a = closed(placed, routed, {"*": bmin}, d)
    c0, _, _ = closed(placed, routed, {"*": 0.0}, d)
    rows.append({"board": b, "side": side, "thin_nets_1B": len(nets_b), "thin_pieces_1B": sum(thin_b.values()),
                 "stages_1B": dict(thin_b), "thin_nets_1A": len(nets_a), "thin_pieces_1A": sum(thin_a.values()),
                 "stages_1A": dict(thin_a), "nets_1B": sorted(nets_b), "C_1B": c1b, "C_1A": c1a, "C_raw": c0,
                 "total": req})


def report():
    rows = []
    for b in BOARDS:
        for side in SIDES:
            if (OUT / b / side / "routed.kicad_pcb").exists():
                analyse(b, side, rows)
    cols = ["board", "side", "thin_nets_1B", "thin_pieces_1B", "stages_1B", "thin_nets_1A", "thin_pieces_1A",
            "stages_1A", "C_1B", "C_1A", "C_raw", "total"]
    with open(OUT / "table.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols])
    s = {}
    for side in SIDES:
        rs = [r for r in rows if r["side"] == side]
        s[side] = {"boards": len(rs), "thin_pieces_1B": sum(r["thin_pieces_1B"] for r in rs),
                   "thin_pieces_1B_from_grid_fallback": sum(r["stages_1B"].get("grid-fallback", 0) for r in rs),
                   "stages_1B": dict(sum((Counter(r["stages_1B"]) for r in rs), Counter())),
                   "C_1B": sum(r["C_1B"] for r in rs), "C_1A": sum(r["C_1A"] for r in rs),
                   "C_raw": sum(r["C_raw"] for r in rs), "total": sum(r["total"] for r in rs)}
    word = None
    if s["on"]["boards"] == s["off"]["boards"] == len(BOARDS):
        none = s["on"]["thin_pieces_1B_from_grid_fallback"] == 0
        word = ("FIXED" if s["on"]["C_1B"] >= s["off"]["C_1B"] else "FIXED-COSTS") if none else "NOT-FIXED"
    s["word"] = word
    s["dC_1A_on_minus_off"] = s["on"]["C_1A"] - s["off"]["C_1A"]
    s["label"] = "informational"
    (OUT / "summary.json").write_text(json.dumps(s, indent=1))
    (OUT / "rows.json").write_text(json.dumps(rows, indent=1))
    print(json.dumps(s)[:1500])


if __name__ == "__main__":
    {"prepare": prepare, "route": route, "report": report}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
