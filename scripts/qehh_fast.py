"""pcb-qehh window step 6 fast loop: v38 command + --widest-first on 2 targets + 5 clean boards (e10 inputs, 600 s).
    python3 scripts/qehh_fast.py [--jobs 4]  -> runs/builder/pcb-qehh/fast/<board>/s0/, rows in fast.jsonl
Informational (builder numbers). OFF = the Referee's stored v37 r1 rows."""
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
OUT = ROOT / "runs/builder/pcb-qehh/fast"
ST = ROOT / "runs/eval/fr-keepout@v37-e10-r1/dev-v2-rs2"
RULES = ROOT / "eval/suites/rs/dev-v2-rs2"
B = ["nunchuk_rf_hw_NunchukRF_V3", "ponchoeduciaaiot_ponchoeduciaaiot", "mini-whip_mini-whip", "deskbot_breakout",
     "E202VAR-Natural-Radio-Receiver_e202var-vlf-radio-receiver", "prog-cc-100mA_prog-cc-100mA",
     "kitspace_trans_switch_volt_amp"]
CMD = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour", "--widest-first"]


def route(b):
    name = "pcbench__" + b
    d = OUT / name / "s0"
    d.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        shutil.copyfile(ST / name / "s0" / ("input" + ext), d / ("input" + ext))
    for f in (RULES / name).iterdir():
        if f.is_file() and f.name not in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru"):
            shutil.copyfile(f, d / f.name)
    shutil.copyfile(RULES / name / "input.kicad_dru", d / "input.kicad_dru")
    cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(d / "input.kicad_pcb"), str(d / "routed.kicad_pcb"),
           "600", "0"] + CMD
    t = time.time()
    with open(d / "candidate.log", "w") as f:
        subprocess.run(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    for ext in (".kicad_pro", ".kicad_dru"):
        shutil.copyfile(d / ("input" + ext), d / ("routed" + ext))
    wall = round(time.time() - t, 1)
    from eval import metrics
    try:
        r = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", wall)
        det = r.get("detail") or {}
        row = {"board": b, "wall_s": wall, "clean": r.get("clean_pass"), "opens": det.get("unconnected_legal"),
               "T3": r.get("T3_drc_errors"), "T1": r.get("T1_shorts")}
    except Exception as e:  # noqa: BLE001
        row = {"board": b, "wall_s": wall, "err": str(e)[:150]}
    with open(OUT.parent / "fast.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    return row


if __name__ == "__main__":
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 4
    with ThreadPoolExecutor(jobs) as ex:
        list(ex.map(route, B))
    print("done")
