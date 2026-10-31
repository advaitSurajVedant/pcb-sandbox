import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval import sexpr  # noqa: E402
from router.fr_keepout import legalize  # noqa: E402

REP = {"violations": [{"type": "clearance", "items": [{"uuid": "lane"}, {"uuid": "foreign"}]},
                      {"type": "track_dangling", "items": [{"uuid": "lane2"}]}]}
ROUTED = {"lane", "foreign", "lane2"}


def test_flag_off_deletes_both():
    assert legalize.offenders(REP, ROUTED, None, None) == {"lane", "foreign", "lane2"}


def test_lane_wins_clash_dangling_still_goes():
    assert legalize.offenders(REP, ROUTED, None, {"lane", "lane2"}) == {"foreign", "lane2"}


def test_lane_vs_input_only_removes_lane():
    rep = {"violations": [{"type": "clearance", "items": [{"uuid": "lane"}, {"uuid": "inp"}]}]}
    assert legalize.offenders(rep, {"lane"}, None, {"lane"}) == {"lane"}


def test_seg_key_and_locked_uuids(monkeypatch):
    seg = sexpr.parse('(kicad_pcb (segment (start 1 2) (end 3 4) (width 0.2) (layer "F.Cu") (net 1) (uuid "u1"))'
                      ' (segment (start 5 5) (end 6 6) (width 0.2) (layer "F.Cu") (net 2) (uuid "u2")))')
    tree = list(seg)[1:] if isinstance(seg[0], str) else list(seg)
    monkeypatch.setattr(legalize, "LOCKED", {("F.Cu", (1.0, 2.0), (3.0, 4.0))})
    assert legalize.locked_uuids(tree) == {"u1"}
