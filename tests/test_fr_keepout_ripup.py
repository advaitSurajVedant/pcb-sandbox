import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from router.fr_keepout import repair, ripup  # noqa: E402


def test_flag_off_by_default():
    assert repair.RIPUP is False


def test_grid_ripup_switch_off_by_default_and_registered_command_unchanged():
    import json
    from router.fr_keepout import __main__ as m
    assert m.GRID_RIPUP is False and m.RIPUP_RESERVE_S == 0.0
    cmd = json.load(open("router/candidates/fr-keepout.json"))["command"]
    assert "--grid-ripup" not in cmd and "--ripup-reserve" not in cmd


def test_no_time_leaves_board_byte_identical(tmp_path):
    out = tmp_path / "b.kicad_pcb"
    out.write_text("x")
    info = ripup.ripup(out, out, tmp_path, time.monotonic() + 1, lambda _p: (0, 1, 0))
    assert out.read_text() == "x" and info["after"] == (0, 1, 0) and info["kept"] == 0


def test_rip_plan_picks_least_copper_other_nets_in_box():
    from eval import sexpr
    src = """(kicad_pcb (net 0 "") (net 1 "A") (net 2 "B") (net 3 "C")
      (footprint "F" (at 0 0)
        (pad "1" smd rect (at 0 0) (size 1 1) (layers "F.Cu") (net 1 "A") (uuid "pa"))
        (pad "2" smd rect (at 10 0) (size 1 1) (layers "F.Cu") (net 1 "A") (uuid "pb")))
      (segment (start 2 0) (end 8 0) (width 0.2) (layer "F.Cu") (net 2) (uuid "s1"))
      (segment (start 2 0.5) (end 3 0.5) (width 0.2) (layer "F.Cu") (net 3) (uuid "s2"))
      (segment (start 2 0.5) (end 3 0.5) (width 0.2) (layer "F.Cu") (net 1) (uuid "s3"))
      (segment (start 2 20) (end 3 20) (width 0.2) (layer "F.Cu") (net 3) (uuid "s4")))"""
    tree = sexpr.parse(src)
    box, plan = ripup.rip_plan(tree, "A", "pa", "pb")
    assert [p[0] for p in plan] == ["C", "B"]          # least copper first, own net and far copper excluded
    assert plan[0][1] == ["s2"]


def test_fr_ripup_flag_off_and_no_time_identical(tmp_path):
    assert repair.FR_RIPUP is False
    out = tmp_path / "b.kicad_pcb"
    out.write_text("x")
    info = ripup.ripup_fr(out, out, tmp_path, time.monotonic() + 1, lambda _p: (0, 1, 0))
    assert out.read_text() == "x" and info["after"] == (0, 1, 0) and info["kept"] == 0
    from router.fr_keepout import reroute
    assert reroute.MIN_S == 60.0


def test_fr_ripup_drc_flag_default_off():
    assert repair.FR_RIPUP_DRC is False
