"""Run apply_rows on the stored js-v5 r1 state-0 placements of the target and control boards. One JSON line each."""
import json
import os
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from router.place import pin_rows as pr  # noqa: E402

BASE = R / "runs/eval/joint-search-v5-place-v2-rs-e9-pin34-r1/place-v2-rs"
tmp = Path(os.environ.get("TMPDIR", "/tmp")) / "pr_many.kicad_pcb"
for bid in sys.argv[1:]:
    p = BASE / bid / "place/placed.ps-work/s0/placed.kicad_pcb"
    res = pr.apply_rows(p, tmp, R / "data/boards/placement" / bid / "fixed.json")
    res["board"] = bid[:24]
    res["why"] = [w[2] for w in res["why"]][:3]
    print(json.dumps(res))
