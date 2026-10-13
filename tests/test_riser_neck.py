import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("rn", Path(__file__).resolve().parent.parent / "scripts" / "riser_neck.py")
rn = importlib.util.module_from_spec(spec)
sys.modules["rn"] = rn
spec.loader.exec_module(rn)

TXT = """(kicad_pcb
\t(net 1 "A")
\t(net 2 "B")
\t(segment
\t\t(start 0 0)
\t\t(end 10 0)
\t\t(width 0.2)
\t\t(layer "F.Cu")
\t\t(net 1)
\t\t(uuid "u1")
\t)
\t(segment
\t\t(start 0 5)
\t\t(end 1 5)
\t\t(width 0.2)
\t\t(layer "F.Cu")
\t\t(net 2)
\t\t(uuid "u2")
\t)
)"""


def test_parse_only_target_nets():
    segs = rn.parse_segments(TXT, {"A"})
    assert len(segs) == 1 and segs[0]["net"] == "A" and abs(segs[0]["len"] - 10) < 1e-9


def test_rewrite_widens_only_chosen():
    segs = rn.parse_segments(TXT, {"A", "B"})
    out = rn.rewrite(TXT, segs, {0})
    assert out.count("(width 0.5)") == 1 and out.count("(width 0.2)") == 1
    assert out.replace("(width 0.5)", "(width 0.2)") == TXT


def test_distance_is_of_the_line_piece():
    assert rn.seg_pt((0, 0), (10, 0), (5, 3)) == 3
    assert abs(rn.seg_pt((0, 0), (10, 0), (13, 4)) - 5) < 1e-9


def test_vkey_ignores_order():
    a = {"type": "t", "items": [{"description": "x", "pos": {"x": 1.001, "y": 2}},
                                {"description": "y", "pos": {"x": 3, "y": 4}}]}
    b = {"type": "t", "items": list(reversed(a["items"]))}
    assert rn.vkey(a) == rn.vkey(b)
