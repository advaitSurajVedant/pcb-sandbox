"""chain_extend of scoreboard/tools/prune_replay.py: which tracks hang on a dangling track (no KiCad needed)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import prune_replay as pr  # noqa: E402
from eval import sexpr  # noqa: E402

HEAD = """(kicad_pcb (version 20241229) (generator "t") (net 0 "") (net 1 "A") (net 2 "B")
 (footprint "x" (layer "F.Cu") (at 0 0) (property "Reference" "R1")
  (pad "1" smd rect (at 0 0) (size 1 1) (layers "F.Cu") (net 1 "A")))
"""


def seg(u, x1, y1, x2, y2, net=1, layer="F.Cu"):
    return f' (segment (start {x1} {y1}) (end {x2} {y2}) (width 0.2) (layer "{layer}") (net {net}) (uuid "{u}"))\n'


def via(u, x, y, net=1):
    return f' (via (at {x} {y}) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net {net}) (uuid "{u}"))\n'


def dangling(*uuids):
    return {"violations": [{"type": "track_dangling", "severity": "error", "items": [{"uuid": u}]} for u in uuids]}


def ext(body, *named):
    return pr.chain_extend(sexpr.parse(HEAD + body + ")"), dangling(*named))


def test_run_up_to_a_pad_is_taken_whole():
    body = seg("s1", 0, 0, 2, 0) + seg("s2", 2, 0, 4, 0) + seg("s3", 4, 0, 4, 3)
    assert ext(body, "s3") == {"s1", "s2"}


def test_stops_at_a_joint_of_three():
    body = seg("s1", 0, 0, 2, 0) + seg("s2", 2, 0, 4, 0) + seg("s3", 4, 0, 4, 3) + seg("b", 2, 0, 2, -3)
    assert ext(body, "s3") == {"s2"}


def test_stops_at_a_via_and_keeps_the_other_layer():
    body = seg("s1", 0, 0, 2, 0) + via("v", 2, 0) + seg("s2", 2, 0, 4, 0, layer="B.Cu") + seg("s3", 4, 0, 4, 3,
                                                                                               layer="B.Cu")
    assert ext(body, "s3") == {"s2"}


def test_stops_where_a_track_ends_on_another_tracks_body():
    body = seg("trunk", 0, 0, 10, 0) + seg("s2", 5, 0, 5, 3) + seg("s3", 5, 3, 8, 3)
    assert ext(body, "s3") == {"s2"}


def test_stops_at_another_net_and_at_a_zone_fill():
    body = seg("s1", 20, 0, 22, 0, net=2) + seg("s3", 22, 0, 24, 0)
    assert ext(body, "s3") == set()
    zone = (' (zone (net 1) (net_name "A") (layer "F.Cu") (uuid "z") (filled_polygon (layer "F.Cu") (pts (xy 29 -1)'
            ' (xy 31 -1) (xy 31 1) (xy 29 1))))\n')
    body = seg("s1", 26, 0, 30, 0) + seg("s2", 30, 0, 34, 0) + seg("s3", 34, 0, 36, 0) + zone
    assert ext(body, "s3") == {"s2"}


def test_island_is_taken_whole_and_unnamed_tracks_are_left():
    body = seg("a", 40, 0, 42, 0) + seg("b", 42, 0, 44, 0) + seg("c", 44, 0, 46, 0) + seg("far", 60, 0, 62, 0)
    assert ext(body, "c") == {"a", "b"}
    assert ext(body) == set()


def test_track_with_both_ends_free_or_none_free_adds_nothing():
    assert ext(seg("solo", 50, 0, 52, 0), "solo") == set()
    body = seg("s1", 0, 0, 2, 0) + seg("s2", 2, 0, 4, 0) + via("v", 4, 0)
    assert ext(body, "s2") == set()
