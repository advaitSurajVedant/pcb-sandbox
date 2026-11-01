"""E312: karabas, E308 arm B pipeline (lanes' copper off the board, PCB_STAGES=1) with only the kept lanes
(runs/builder/e312/gate.json from scripts/e312_lanes.py, passed as --lane-gate with --lane-ribbon gated).
usage: e312_launch.py [--dry]    Out: runs/builder/e312/run/ (routed.kicad_pcb, stages/, run.json)."""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router import e308_launch as e8  # noqa: E402

ROOT = e8.ROOT
D = ROOT / "runs/builder/e312/run"
BID, BUD = e8.B["karabas"][0], e8.B["karabas"][2]


def cmd():
    c = ["uv", "run", "python", "-m", "router.fr_keepout", str(D / "input.kicad_pcb"), str(D / "routed.kicad_pcb"), str(BUD), "0"]
    return c + e8.FLAGS + ["--lane-ribbon", "gated", "--lane-keep", "--lane-gate", str(ROOT / "runs/builder/e312/gate.json")]


def main():
    c = cmd()
    if "--dry" in sys.argv:
        print("E308_ARM=B", " ".join(c[4:]))
        return
    D.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        s = e8.FR / BID / ("input" + ext)
        if s.exists():
            shutil.copy(s, D / ("input" + ext))
    t0 = time.time()
    p = subprocess.Popen(c, cwd=ROOT, env=dict(e8.ENV, E308_ARM="B"), stdout=open(D / "log.json", "w"),
                         stderr=open(D / "err.log", "w"))
    p.wait()
    print(json.dumps(e8.finish("karabas", D, t0, p.returncode)), flush=True)


if __name__ == "__main__":
    main()
