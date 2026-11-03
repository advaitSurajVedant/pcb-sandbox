"""E315 step 3 launcher (DO NOT launch before the stop-line decision): Aleste, Router v40's stages + lane lay with via rows
(E315_ROWS = runs/builder/e315/viarows.json), lanes exported as fixed wire + vias, budget as E227's FIX arm, PCB_STAGES=1.
--dry prints the command. Out: runs/builder/e315/L/ (routed.kicad_pcb, stages/, run.json)."""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router import e308_launch as e8  # noqa: E402

ROOT = e8.ROOT
BID = "pcbench__Aleste-520EX_aleste"
D = ROOT / "runs/builder/e315/L"


def budget():
    from eval import budget as b
    return int(min(14400.0, max(600.0, 6.0 * b.for_board("dev-v2-rs2", BID)["required"])))


def main():
    bud = 1234 if "--dry" in sys.argv else budget()
    c = ["uv", "run", "python", "-m", "router.fr_keepout", str(D / "input.kicad_pcb"), str(D / "routed.kicad_pcb"), str(bud), "0"] + e8.FLAGS
    c += ["--lane-ribbon", "all", "--lane-keep"]
    env = dict(e8.ENV, E308_ARM="B", E315_ROWS=str(ROOT / "runs/builder/e315/viarows.json"))
    if "--dry" in sys.argv:
        print("E308_ARM=B E315_ROWS=viarows.json E299_FIXALL=1 PCB_STAGES=1", " ".join(c[4:]))
        return
    D.mkdir(parents=True, exist_ok=True)
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        s = e8.FR / BID / ("input" + ext)
        if s.exists():
            shutil.copy(s, D / ("input" + ext))
    t0 = time.time()
    p = subprocess.Popen(c, cwd=ROOT, env=env, stdout=open(D / "log.json", "w"), stderr=open(D / "err.log", "w"))
    p.wait()
    r = dict(e8.finish("srambo", D, t0, p.returncode), board="aleste", budget_s=bud)
    (D / "run.json").write_text(json.dumps(r))
    print(json.dumps(r), flush=True)


if __name__ == "__main__":
    main()
