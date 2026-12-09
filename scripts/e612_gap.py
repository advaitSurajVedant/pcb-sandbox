"""E612: actual edge gap of each failing control leg's original tracks to the nearest foreign track/pad, vs the rule clearance."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e611_legs as E  # noqa: E402
from e611_legs import A  # noqa: E402
from e612_cause import d_seg  # noqa: E402

for name, r, i, d in E.boards():
    if not any(s in name for s in ("P8000", "tiny-8088", "srambo")):
        continue
    rows = json.loads((E.ROOT / "runs/e612" / ("cause_" + name + ".json")).read_text())
    rb = A.parse_board(str(r))
    clr = dict(A.board_rules(str(i), None, routed=rb))["clearance"]
    by = {}
    for ni, n in enumerate(rb["nets"]):
        if n:
            for lg in E.legs_of(rb, ni):
                if not lg["vias"] and lg["tracks"] and len(lg["pads"]) >= 2:
                    by.setdefault((n, round(sum(math.hypot(t[0] - t[2], t[1] - t[3]) for t in lg["tracks"]), 1)), lg)
    out = []
    for x in rows:
        if x["found"]:
            continue
        lg = by.get((x["net"], x["len"]))
        if not lg:
            continue
        ni = rb["nets"].index(x["net"])
        mg = 9.0
        ft = [t for t in rb["tracks"] if t[6] != ni]
        for t in lg["tracks"]:
            for u in ft:
                if u[5] == t[5] and max(min(u[0], u[2]) - max(t[0], t[2]), min(t[0], t[2]) - max(u[0], u[2])) < 1 and max(min(u[1], u[3]) - max(t[1], t[3]), min(t[1], t[3]) - max(u[1], u[3])) < 1:
                    for px, py in ((t[0], t[1]), (t[2], t[3]), ((t[0] + t[2]) / 2, (t[1] + t[3]) / 2)):
                        mg = min(mg, d_seg(px, py, u[0], u[1], u[2], u[3]) - t[4] / 2 - u[4] / 2)
        out.append(round(mg - clr, 3))
    print(name[:8], "clr", clr, "slack (gap-clr) of failing legs:", sorted(out))
