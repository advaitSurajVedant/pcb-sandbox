"""pcb-bqd (3): screen the reserve boards. usage: place_reserve.py route BOARD... | check BOARD...
route: v19 (6263c98) on the canonical reference, 300 s seed 0, to runs/builder/pl/routed/BOARD (one process per board
       is started by the caller in parallel). Appends runs/builder/pl/reserve_route.jsonl (T0 vs canonical reference).
check: Referee P0 (python -m eval.placement INPUT REFERENCE FIXED) -> runs/builder/pl/reserve_p0.jsonl."""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

R = Path(__file__).resolve().parent.parent
PL = R / "runs/builder/pl"
mode, boards = sys.argv[1], sys.argv[2:]
if mode == "route":
    sys.path.insert(0, str(R))
    sys.path.insert(0, str(R / "runs/builder/v19"))
    from eval import metrics
    from router.fr_keepout.__main__ import route
    for b in boards:
        src, dst = PL / b, PL / "routed" / b
        dst.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / "reference.kicad_pcb", dst / "input.kicad_pcb")
        for ext in (".kicad_pro", ".kicad_dru"):
            if (src / f"reference{ext}").exists():
                shutil.copyfile(src / f"reference{ext}", dst / f"input{ext}")
        t0 = time.monotonic()
        rec: dict = dict(board=b)
        try:
            route(dst / "input.kicad_pcb", dst / "out.kicad_pcb", 300.0, 0)
            w = time.monotonic() - t0
            t = metrics.tiers(dst / "input.kicad_pcb", dst / "out.kicad_pcb", w, src / "reference.kicad_pcb")
            rec.update(wall_s=round(w, 1), T0=t["T0_integrity_ok"], T1=t["T1_shorts"], T2=t["T2_legal_completion"],
                       T3=t["T3_drc_errors"])
        except Exception as e:  # noqa: BLE001
            rec.update(error=str(e)[:200])
        with open(PL / "reserve_route.jsonl", "a") as f:
            f.write(json.dumps(rec) + "\n")
else:
    for b in boards:
        d = PL / b
        p = subprocess.run([sys.executable, "-m", "eval.placement", str(d / "input.kicad_pcb"),
                            str(d / "reference.kicad_pcb"), str(d / "fixed.json")],
                           capture_output=True, text=True, cwd=R, timeout=600)
        with open(PL / "reserve_p0.jsonl", "a") as f:
            f.write(json.dumps(dict(board=b, rc=p.returncode, out=p.stdout[-700:], err=p.stderr[-200:])) + "\n")
