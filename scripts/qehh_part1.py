"""pcb-qehh PART 1: 2x2 (e9/e10 inputs x budget 300/600) of v34's registered command on 4 boards.
    python3 scripts/qehh_part1.py <budget> [--jobs 4]  -> runs/builder/pcb-qehh/cells/<inp>-<budget>/<board>/
Run once per budget (8 routes each, foreground). Summary: python3 scripts/qehh_part1.py --table"""
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "runs/builder/pcb-qehh"
SRC = {"e9": (ROOT / "runs/eval/fr-keepout@v34-e9-r1/dev-v2-rs", ROOT / "eval/suites/rs/dev-v2-rs"),
       "e10": (ROOT / "runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2", ROOT / "eval/suites/rs/dev-v2-rs2")}
B = ["hm-mod-rpi-rtc_hm-mod-rpi-rtc", "nunchuk_rf_hw_NunchukRF_V3", "ponchoeduciaaiot_ponchoeduciaaiot",
     "wavegen_waveform-generator"]
V34 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal"]


def route(args):
    inp, b, budget = args
    st, rules = SRC[inp]
    name = "pcbench__" + b
    d = OUT / "cells" / f"{inp}-{budget}" / name / "s0"
    d.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        shutil.copyfile(st / name / "s0" / ("input" + ext), d / ("input" + ext))
    if (rules / name).is_dir():
        for f in (rules / name).iterdir():
            if f.is_file() and f.name not in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru"):
                shutil.copyfile(f, d / f.name)
    cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"),
           str(budget), "0"] + V34
    t = time.time()
    with open(d / "candidate.log", "w") as f:
        subprocess.run(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    # suite way: project files next to routed
    for ext in (".kicad_pro", ".kicad_dru"):
        shutil.copyfile(d / ("input" + ext), d / ("routed" + ext))
    return inp, b, budget, round(time.time() - t, 1)


def score(inp, b, budget, wall):
    from eval import metrics
    d = OUT / "cells" / f"{inp}-{budget}" / ("pcbench__" + b) / "s0"
    try:
        t = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", wall)
        det = t.get("detail") or {}
        return {"inp": inp, "board": b, "budget": budget, "wall_s": wall, "clean": t.get("clean_pass"),
                "opens": det.get("unconnected_legal"), "T3": t.get("T3_drc_errors")}
    except Exception as e:  # noqa: BLE001
        return {"inp": inp, "board": b, "budget": budget, "wall_s": wall, "err": str(e)[:150]}


def main():
    if sys.argv[1] == "--table":
        rows = [json.loads(x) for x in (OUT / "rows.jsonl").read_text().splitlines()]
        for r in rows:
            print(r["board"][:22], r["inp"], r["budget"], r.get("clean"), r.get("opens"), r.get("T3"), r.get("wall_s"), r.get("err"))
        return
    budget = int(sys.argv[1])
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 4
    work = [(i, b, budget) for i in ("e9", "e10") for b in B]
    with ThreadPoolExecutor(jobs) as ex:
        res = list(ex.map(route, work))
    with open(OUT / "rows.jsonl", "a") as f:
        for r in res:
            f.write(json.dumps(score(*r)) + "\n")
    print("done", budget)


if __name__ == "__main__":
    main()
