"""E293: a named lane segment is cut back to its last joint, not deleted; a non-lane stub is still deleted."""
from router.fr_keepout import dangling, legalize
from eval import sexpr

BOARD = """(kicad_pcb (net 0 "") (net 1 "A")
(segment (start 0 0) (end 10 0) (width 0.2) (layer "F.Cu") (net 1) (uuid "lane"))
(segment (start 6 0) (end 6 5) (width 0.2) (layer "F.Cu") (net 1) (uuid "join"))
(segment (start 0 9) (end 5 9) (width 0.2) (layer "F.Cu") (net 1) (uuid "stub"))
)"""


def test_lane_cut_at_last_joint(tmp_path):
    f = tmp_path / "o.kicad_pcb"
    f.write_text(BOARD)
    keys = {legalize.seg_key(c) for c in sexpr.parse_file(f) if sexpr.head(c) == "segment"
            and sexpr.find(c, "uuid")[1] == "lane"}
    info = {"lane_cut": 0}
    cuts = dangling._lane_cuts(f, {"lane", "stub"}, {"lane": (10, 0), "stub": (5, 9)}, keys, info)
    assert list(cuts) == ["lane"] and info["lane_cut"] == 1
    which, q = cuts["lane"]
    assert which == "end" and abs(q[0] - 6) < 1e-6 and abs(q[1]) < 1e-6
