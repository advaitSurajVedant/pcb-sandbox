"""pcb-s3wl PART 1: pour lever check on stored v37 r1 routes (no routing). Builder numbers, informational.
Usage: s3wl_part1.py <board>...   -> runs/builder/pcb-s3wl/step/<board>.json  (clean boards: pass skipped on purpose,
a clean board has nothing to close; we only record that no pour is added)."""
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

ROOT = Path("/home/advait/pcb-sandbox")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "runs/builder/pcb-bcw0"))
os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
import step5_pour as p  # noqa: E402

p.EV = ROOT / "runs/eval/fr-keepout@v37-e10-r1/dev-v2-rs2"
p.OUT = ROOT / "runs/builder/pcb-s3wl/step"


def score2(inp, routed):
    from eval import metrics
    r = metrics.tiers(inp, routed)
    det = r["detail"]
    rj = det["required_joins"]
    return {"opens": det["unconnected_legal"], "joins_missing": rj["suite_nets"] - rj["made"], "errors": r["T3_drc_errors"],
            "shorts": r["T1_shorts"], "integrity": r["T0_integrity_ok"],
            "integ_diffs": None if r["T0_integrity_ok"] else det["integrity"]["first_diffs"][:3], "clean": r["clean_pass"]}


p.score = score2

if __name__ == "__main__":
    p.OUT.mkdir(parents=True, exist_ok=True)
    for b in sys.argv[1:]:
        try:
            p.main(b)
        except Exception as e:
            print(b, "ERROR", repr(e)[:300])
