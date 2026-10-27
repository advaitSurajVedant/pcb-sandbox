"""E155: pick the route per board from the input alone. area_per_conn = bbox area / connections (sum(pads-1) per net) <= 16.0 mm2
-> via-free plan (E136) with 15% take-back (E140 K15) then Freerouting; else Router v40 unchanged. Threshold fixed in runs/builder/e155/s1.json."""
import importlib.util
from pathlib import Path

THRESHOLD = 16.0


def area_per_conn(inp) -> float:
    root = Path(__file__).resolve().parents[2]
    s = importlib.util.spec_from_file_location("autopsy_e155", root / "tools/autopsy.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    b = m.parse_board(str(inp))
    nets = {}
    for p in b["pads"]:
        if p[7]:
            nets.setdefault(p[7], set()).add((p[0], p[1]))
    conn = sum(len(v) - 1 for v in nets.values() if len(v) > 1)
    x0, y0, x1, y1 = b["bbox"]
    return (x1 - x0) * (y1 - y0) / max(conn, 1)


def is_plan_board(inp) -> bool:
    return area_per_conn(inp) <= THRESHOLD
