"""Run fr-keepout on smoke cases and score them informationally (eval.metrics.tiers).

usage: uv run python scripts/run_fr_keepout.py <board_id> [<board_id> ...] [--budget 300]
Cases come from runs/suites/smoke/<id>/ (eval/suites/build.py); outputs in runs/bxv/<id>/. One JSON line per board.
"""
from __future__ import annotations

import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from eval import metrics  # noqa: E402
from router import fr_keepout  # noqa: E402,F401
from router.fr_keepout.__main__ import route  # noqa: E402


def main(argv):
    budget = 300.0
    if "--budget" in argv:
        i = argv.index("--budget")
        budget = float(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    for bid in argv:
        src = ROOT / "runs" / "suites" / "smoke" / bid
        dst = ROOT / "runs" / "bxv" / bid
        dst.mkdir(parents=True, exist_ok=True)
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            if (src / f"input{ext}").exists():
                shutil.copyfile(src / f"input{ext}", dst / f"input{ext}")
        t0 = time.monotonic()
        info = route(dst / "input.kicad_pcb", dst / "out.kicad_pcb", budget, 0)
        wall = time.monotonic() - t0
        t = metrics.tiers(dst / "input.kicad_pcb", dst / "out.kicad_pcb", wall, src / "reference.kicad_pcb")
        print(json.dumps({"board": bid, "wall_s": round(wall, 1), "T0": t["T0_integrity_ok"],
                          "T1": t["T1_shorts"], "T2": t["T2_legal_completion"], "T3": t["T3_drc_errors"],
                          "keepouts": info.get("keepouts"), "legalize": info.get("legalize"),
                          "flags": t["flags"]}))


if __name__ == "__main__":
    main(sys.argv[1:])
