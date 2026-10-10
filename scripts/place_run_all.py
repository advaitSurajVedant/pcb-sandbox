"""pcb-g6o step 1: run the placer v1 on the place-v1 boards and check each placed board (informational P0).

usage: python3 scripts/place_run_all.py [--budget-s 300] [--jobs 4] [BOARD ...]
Outputs: runs/builder/placement-v1/BOARD/{placed.kicad_pcb, placed.kicad_pro, drc.json} and
         runs/builder/placement-v1/p0.jsonl (board, pass, causes, fails, free parts, seconds, hpwl, kicad_free_overlaps).
P0 check = scripts/place_p0.py's pcbnew checks with the placed board in place of reference (no 'below outline' test),
plus kicad-cli DRC courtyards_overlap items that name a free part. Prints one JSON summary line.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
sys.path.insert(0, str(R / "scripts"))
import place_p0  # noqa: E402
from router.place.make_input import KICAD_PYTHON, KICAD_VERSION  # noqa: E402

SUITE = R / "data/boards/placement"
OUT = R / os.environ.get("PLACE_OUT", "runs/builder/placement-v2")
CPUS = "8-15,24-31"
SKIP = {"raspberrypi-3-usb-hub_usb_hub"}

_s = place_p0.SCRIPT.replace('d + "/reference.kicad_pcb"', "sys.argv[3]")
_a = _s.index("for u in free:\n    pl = poly(II[u])")
_b = _s.index("area = P.SHAPE_POLY_SET()")
SCRIPT = _s[:_a] + _s[_b:]


def check(board):
    src, out = SUITE / board, OUT / board
    p = subprocess.run([KICAD_PYTHON, "-c", SCRIPT, KICAD_VERSION, str(src), str(out / "placed.kicad_pcb")],
                       capture_output=True, text=True, timeout=300)
    ln = [x for x in p.stdout.splitlines() if x.startswith("{")]
    return json.loads(ln[-1]) if ln else {"ok": False, "error": (p.stderr or "")[-200:]}


def drc_free(board):
    out = OUT / board
    subprocess.run(["taskset", "-c", CPUS, str(R / "tools/kicad-cli"), "pcb", "drc", "--format", "json",
                    "--severity-all", "-o", str(out / "drc.json"), str(out / "placed.kicad_pcb")],
                   capture_output=True, timeout=300)
    free = {f["ref"] for f in json.load(open(SUITE / board / "fixed.json"))["free"]}
    n = 0
    for v in json.load(open(out / "drc.json")).get("violations", []):
        if v.get("type") != "courtyards_overlap":
            continue
        refs = [m.group(1) for it in v.get("items", []) if (m := re.search(r"Footprint (\S+)", it.get("description", "")))]
        if not refs or any(r in free for r in refs):
            n += 1
    return n


def one(args):
    board, budget = args
    out = OUT / board
    out.mkdir(parents=True, exist_ok=True)
    row = {"board": board}
    try:
        p = subprocess.run(
            ["taskset", "-c", CPUS, "uv", "run", "python", "-m", "router.place.placer", str(SUITE / board / "input.kicad_pcb"),
             str(SUITE / board / "fixed.json"), str(out / "placed.kicad_pcb"), "--budget-s", str(budget),
             "--channel", os.environ.get("PLACE_CHANNEL", "0"),
             "--spread", os.environ.get("PLACE_SPREAD", "0")],
            capture_output=True, text=True, timeout=budget + 120, cwd=R)
        ln = [x for x in p.stdout.splitlines() if x.startswith("{")]
        s = json.loads(ln[-1]) if ln else {"ok": False, "error": (p.stderr or "")[-200:]}
        row.update(placer_ok=bool(s.get("ok")), seconds=s.get("seconds"), hpwl=s.get("hpwl"), free_parts=s.get("free"),
                   grid=s.get("grid"), channel=s.get("channel"), error=s.get("error"))
        if s.get("ok"):
            c = check(board)
            row.update(fails=c.get("fails"), causes=c.get("causes"), check_ok=c.get("ok"), check_error=c.get("error"))
            row["kicad_free_overlaps"] = drc_free(board)
            row["pass"] = bool(c.get("ok")) and not c.get("fails") and not c.get("causes") and row["kicad_free_overlaps"] == 0
        else:
            row["pass"] = False
            row["causes"] = ["placer_no_room" if p.returncode == 3 else "placer_error"]
    except Exception as e:  # noqa: BLE001
        row.update({"pass": False, "causes": ["exception"], "error": str(e)[:200]})
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("boards", nargs="*")
    ap.add_argument("--budget-s", type=float, default=300)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", help="output folder (default PLACE_OUT)")
    ap.add_argument("--channel", help="placer --channel (default PLACE_CHANNEL)")
    ap.add_argument("--spread", help="placer --spread (default PLACE_SPREAD)")
    a = ap.parse_args()
    global OUT
    if a.out:
        OUT = R / a.out
    if a.channel is not None:
        os.environ["PLACE_CHANNEL"] = a.channel
    if a.spread is not None:
        os.environ["PLACE_SPREAD"] = a.spread
    boards = a.boards or sorted(d.name for d in SUITE.iterdir() if (d / "fixed.json").exists() and d.name not in SKIP)
    with ThreadPoolExecutor(a.jobs) as ex:
        rows = list(ex.map(one, [(b, a.budget_s) for b in boards]))
    OUT.mkdir(parents=True, exist_ok=True)
    pth = OUT / ("p0.jsonl" if not a.boards else "p0_partial.jsonl")
    with open(pth, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    c = Counter()
    for r in rows:
        if r["pass"]:
            c["pass"] += 1
        else:
            for x in (r.get("causes") or []) + [f.split(" ")[0] for f in (r.get("fails") or [])]:
                c[x] += 1
            if r.get("kicad_free_overlaps"):
                c["kicad_overlap"] += 1
    secs = [(r.get("seconds") or 0, r["board"]) for r in rows]
    print(json.dumps({"n": len(rows), **c, "slowest": max(secs) if secs else None}))


if __name__ == "__main__":
    main()
