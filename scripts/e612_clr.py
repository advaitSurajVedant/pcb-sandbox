import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e611_legs as E  # noqa: E402
from e611_legs import A, MF  # noqa: E402
from router.finish import grouped_vias as G  # noqa: E402

for name, r, i, d in E.boards():
    if not any(s in name for s in ("P8000", "tiny-8088", "srambo")):
        continue
    rb = A.parse_board(str(r))
    rules = dict(A.board_rules(str(i), None, routed=rb))
    print(name[:8], "rule", rules["clearance"], "eff", G.effective_clearance(str(r), str(i), rules["clearance"]), "edge", rules["edge_clearance"], "via", rules["via"])
