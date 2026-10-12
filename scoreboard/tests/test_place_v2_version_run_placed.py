"""Tests of the placed-board ruling in scoreboard/tools/place_v2_version_run.py (pcb-jy5i step 3) on made-up rows:
a run from a main tree whose router/ moved counts only when every placed board's sha256 equals the reference run's."""
import importlib.util
from pathlib import Path

_p = Path(__file__).resolve().parent / "test_place_v2_version_run.py"
_s = importlib.util.spec_from_file_location("t_place_v2_version_run", _p)
T = importlib.util.module_from_spec(_s)
_s.loader.exec_module(T)
V = T.V


def case():
    c = T.case()
    for r in c["rows"]:
        r["sha256"] = {"input": "i", "placed": "p-" + r["board"], "routed": "r"}
    return c, {"run_id": "ref-run", "placed": {b: "p-" + b for b in T.IDS}}


def build(c, ref):
    return V.build(T.RUN, 3, c["rows"], c["summary"], c["meta"], c["tree"], c["loads"], T.IDS, "x", c["tsv"], c["e0"],
                   placed_ref=ref)


def test_all_placed_boards_equal_passes_and_is_written():
    rep = build(*case())
    assert rep["checks"]["placed_boards_equal_the_reference_run"] is True and rep["checks_failed"] == []
    pb = rep["tree"]["placed_boards"]
    assert pb["equal"] == 35 and pb["of"] == 35 and pb["differ"] == [] and pb["reference_run"] == "ref-run"
    md = V.markdown(rep)
    assert "ref-run's by sha256: 35 of 35." in md and md.rstrip().splitlines()[-1].startswith("- Closing checks")


def test_one_differing_placed_board_fails_the_run():
    c, ref = case()
    c["rows"][7]["sha256"]["placed"] = "other"
    rep = build(c, ref)
    assert rep["checks_failed"] == ["placed_boards_equal_the_reference_run"]
    assert rep["complete_run_for_the_verdict"] is False and rep["tree"]["placed_boards"]["differ"] == ["b07"]
    assert rep["tree"]["placed_boards"]["equal"] == 34 and "(differ: b07)" in V.markdown(rep)


def test_missing_placed_sha_on_either_side_fails():
    c, ref = case()
    c["rows"][2]["sha256"]["placed"] = None
    assert build(c, ref)["tree"]["placed_boards"]["differ"] == ["b02"]
    c, ref = case()
    del ref["placed"]["b05"]
    assert build(c, ref)["tree"]["placed_boards"]["differ"] == ["b05"]
    c, ref = case()
    del c["rows"][9]["sha256"]
    assert build(c, ref)["checks"]["placed_boards_equal_the_reference_run"] is False
    c, ref = case()
    del c["rows"][11]  # no row at all: named as missing and as a placed-board difference
    rep = build(c, ref)
    assert "b11" in rep["tree"]["placed_boards"]["differ"] and "b11" in rep["stop_rows"]


def test_a_run_without_the_ruling_has_no_such_check_or_block():
    c, _ = case()
    rep = T.build(c)
    assert "placed_boards_equal_the_reference_run" not in rep["checks"] and "placed_boards" not in rep["tree"]
    assert "by sha256" not in V.markdown(rep)


def test_cfg_names_run_3_against_run_1_only():
    assert V.CFG["placed_ref"] == {3: 1} and V.CFG["runs"][3][0].endswith("-r3")
    assert V.CFG["runs"][1][0].endswith("-r1") and "c28ee7c" in V.PLACED_RULE
