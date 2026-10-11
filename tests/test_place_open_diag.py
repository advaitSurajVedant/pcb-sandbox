import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import place_open_diag as P

DRC = {"unconnected_items": [
    {"items": [{"description": "Pad 2 [GNDA] of C18 on F.Cu", "pos": {"x": 1.0, "y": 1.0}},
               {"description": "Track [GNDA] on F.Cu, length 2.1800 mm", "pos": {"x": 4.0, "y": 5.0}}]},
    {"items": [{"description": "Track [/CS] on B.Cu, length 0.3 mm", "pos": {"x": 0, "y": 0}},
               {"description": "Track [/CS] on F.Cu, length 1 mm", "pos": {"x": 3, "y": 4}}]}]}
LOG = {"fr_final": {"unrouted": 1}, "legalize": {"deleted": 2}, "starved": {"deleted": 0},
       "fallback": {"batches": [{"nets": ["GNDA"], "accepted": 0}], "end_left_s": 243.3}, "total_s": 31.7}


def test_rows():
    rows = P.build_rows("b", DRC, LOG)
    assert len(rows) == 2
    r = rows[0]
    assert r["kinds"] == "pad-track" and r["net"] == "GNDA" and r["dist_mm"] == 5.0
    assert r["a"]["ref_pad"] == "C18.2" and r["b"]["ref_pad"] == "track" and r["b"]["layer"] == "F.Cu"
    assert r["fallback_tried"] and not r["fallback_accepted"] and r["left_s"] == 243.3
    assert r["legalize_deleted"] == 2
    assert rows[1]["kinds"] == "track-track" and rows[1]["dist_mm"] == 5.0


def test_need():
    assert abs(P.need_gap(0.2, 0.25) - 0.65) < 1e-9


def _row(**k):
    base = {"need_mm": 0.65, "left_s": 100, "fr_unrouted": 1}
    base.update(k)
    return base


def test_clusters():
    bad, ok = {"gap_pad": 0.3, "gap_edge": 9}, {"gap_pad": 0.9, "gap_edge": 9}
    assert P.clusters(_row(g_a={"v4": bad, "human": ok})) == ["G1"]
    assert P.clusters(_row(g_a={"v4": bad, "human": bad})) == ["G4"]
    r = _row(g_a={"v4": bad, "human": ok}, part_dist={"v4": 10, "human": 4}, same_side={"v4": False, "human": True})
    assert P.clusters(r) == ["G1", "G2", "G3"]
    assert P.clusters(_row(left_s=10)) == ["G5"]
    assert P.clusters(_row(fr_unrouted=0)) == ["REST"]
