import importlib.util
from pathlib import Path

sp = importlib.util.spec_from_file_location("e381", Path(__file__).resolve().parents[1] / "router/e381_corridor.py")
m = importlib.util.module_from_spec(sp)
sp.loader.exec_module(m)


def test_corridor_extraction():
    by = {"A": [(0, 0, 3, 4, 0.2, "F.Cu")], "B": [(0, 1, 0, 3, 0.2, "B.Cu")], "C": []}
    segs, info = m.corridor_segments([{"nets": ["A", "B"]}, {"nets": ["A", "C", "D"]}, {"nets": ["C", "D"]}], by)
    assert info[0] == {"nets": 2, "with_trunk": True, "mm": 7.0}
    assert not info[1]["with_trunk"] and info[1]["mm"] == 0.0 and not info[2]["with_trunk"]
    assert segs[0] == {"net": "A", "layer": "F.Cu", "w": 0.2, "a": [0, 0], "b": [3, 4]} and len(segs) == 2
