"""Try apply_rows on one placement board: pr_try.py BOARD_ID OUT.kicad_pcb. Prints one JSON line."""
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import pcbnew  # noqa: E402

from router.place import pin_rows as pr  # noqa: E402

bid = sys.argv[1]
d = R / "tests/data/pin_rows"
out = Path(sys.argv[2])
res = pr.apply_rows(d / "driverino_placed.kicad_pcb", out, d / "driverino_fixed.json")
b0 = pr._load(pcbnew.LoadBoard(str(d / "driverino_placed.kicad_pcb")))
b1 = pr._load(pcbnew.LoadBoard(str(out)))
gs = pr.find_groups(b0)
print(json.dumps({**res, "in_row_before": sum(pr.in_row(g, b0) for g in gs),
                  "in_row_after": sum(pr.in_row(g, b1) for g in gs)}))
