"""e4 own checks on a small in-memory board: eval_track_width (new tracks under the floor) and the layer span of
blind/buried/micro vias in the pad and end-point checks (pcb-a69, Fomu micro vias under F.Cu USB pads)."""
import json

from eval import geom, metrics, sexpr

BOARD = """(kicad_pcb (version 20241229) (generator "pcbnew")
 (layers (0 "F.Cu" signal) (4 "In1.Cu" signal) (6 "In2.Cu" signal) (2 "B.Cu" signal) (25 "Edge.Cuts" user))
 (net 0 "") (net 1 "A") (net 2 "B")
 (footprint "t:pad" (layer "F.Cu") (at 10 10)
  (property "Reference" "U1" (at 0 0) (layer "F.SilkS"))
  (pad "1" smd rect (at 0 0) (size 2 2) (layers "F.Cu" "F.Paste" "F.Mask") (net 1 "A")))
 (gr_rect (start 0 0) (end 30 30) (layer "Edge.Cuts"))
 %s)"""


def via(x, y, net, a="F.Cu", b="B.Cu", kind="", u="v1"):
    return f'(via {kind} (at {x} {y}) (size 0.3) (drill 0.1) (layers "{a}" "{b}") (net {net}) (uuid "{u}"))'


def seg(x1, y1, x2, y2, net, layer="F.Cu", w=0.2, u="s1"):
    return (f'(segment (start {x1} {y1}) (end {x2} {y2}) (width {w}) (layer "{layer}") (net {net}) '
            f'(uuid "{u}"))')


def board(*items):
    return sexpr.parse(BOARD % " ".join(items))


def types(tree, **kw):
    return sorted(o["type"] for o in metrics.own_checks(tree, **kw))


def test_micro_via_under_f_cu_pad_of_other_net_is_not_flagged():
    assert types(board(via(10, 10, 2, "In2.Cu", "B.Cu", "micro"))) == []
    assert types(board(via(10, 10, 2, "B.Cu", "In1.Cu", "blind"))) == []


def test_via_reaching_the_pad_layer_is_still_flagged():
    assert types(board(via(10, 10, 2))) == ["eval_net_mismatch"]  # through via: every copper layer
    assert types(board(via(10, 10, 2, "F.Cu", "In1.Cu", "micro"))) == ["eval_net_mismatch"]
    assert types(board(via(10, 10, 1, "F.Cu", "In1.Cu", "micro"))) == []  # same net


def test_via_span_and_layers_of():
    t = board(via(5, 5, 2, "In2.Cu", "F.Cu", "blind"), via(6, 6, 2))
    blind, through = sexpr.children(t, "via")
    assert geom.via_span(blind) == ["F.Cu", "In1.Cu", "In2.Cu"] and geom.layers_of(blind) == geom.via_span(blind)
    assert geom.via_span(through) is None and geom.layers_of(through) == ["*.Cu"]


def test_end_point_check_uses_the_via_span():
    # B.Cu-In2.Cu micro via of net B under the end of an F.Cu track of net A: different layers, no contact
    assert types(board(via(20, 20, 2, "In2.Cu", "B.Cu", "micro"), seg(15, 20, 20, 20, 1))) == []
    assert types(board(via(20, 20, 2, "In2.Cu", "B.Cu", "micro"), seg(15, 20, 20, 20, 1, "B.Cu"))) == \
        ["eval_net_mismatch", "eval_net_mismatch"]
    assert types(board(via(20, 20, 2), seg(15, 20, 20, 20, 1))) == ["eval_net_mismatch", "eval_net_mismatch"]


def test_new_tracks_under_the_floor_are_flagged():
    t = board(seg(15, 20, 20, 20, 1, w=0.0, u="z"), seg(15, 22, 20, 22, 1, w=0.05, u="n"),
              seg(15, 24, 20, 24, 1, w=0.1, u="ok"))
    got = metrics.own_checks(t, floor=0.1)
    assert sorted((o["uuid"], o["width"]) for o in got if o["type"] == "eval_track_width") == [("n", 0.05), ("z", 0.0)]
    assert types(t) == []  # no floor given: no width check


def test_tracks_kept_from_the_input_are_never_flagged():
    old = seg(15, 22, 20, 22, 1, w=0.05, u="n")
    inp = board(old)
    rtd = board(seg(20, 22, 15, 22, 1, w=0.05, u="other-uuid"))  # same track, reversed, new uuid
    assert types(rtd, floor=0.1, input_tracks=metrics.track_keys(inp)) == []
    assert types(rtd, floor=0.1) == ["eval_track_width"]


def test_width_floor_reads_the_input_project(tmp_path):
    b = tmp_path / "x.kicad_pcb"
    b.write_text("(kicad_pcb)")
    assert metrics.width_floor(b) == metrics.MIN_TRACK_MM == 0.1  # no project file
    b.with_suffix(".kicad_pro").write_text(json.dumps({"board": {"design_settings": {"rules": {"min_track_width": 0.2}}}}))
    assert metrics.width_floor(b) == 0.2
    b.with_suffix(".kicad_pro").write_text(json.dumps({"board": {"design_settings": {"rules": {"min_track_width": 0}}}}))
    assert metrics.width_floor(b) == 0.1
