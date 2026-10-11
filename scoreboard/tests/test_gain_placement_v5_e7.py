"""decide() and verdict() of scoreboard/tools/gain_placement_v5_e7.py: the RULES section of the placement-v5 report
(pcb-tfe9) on made-up rows. No stored run is read."""
import importlib.util
from pathlib import Path

import pytest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "gain_placement_v5_e7.py"
spec = importlib.util.spec_from_file_location("gain_placement_v5_e7_under_test", TOOL)
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)

IDS = ["a", "b", "c", "d", "e"]
RR = {"a", "b", "e"}   # the boards with a re-run row


def row(t2=1.0, clean=True, p0=True, t0=True, t1=0):
    return {"P0_ok": p0, "placer": {"status": "ok"}, "router": {"status": "ok"},
            "tiers": {"T0_integrity_ok": t0, "T1_shorts": t1, "T2_legal_completion": t2, "clean_pass": clean,
                      "detail": {}}}


def bar(**over):
    out = {b: {"T2": 1.0, "T2_by_run": [1.0] * 3, "clean_by_run": [True] * 3} for b in IDS}
    for b, (t, c) in over.items():
        out[b] = {"T2": sum(t) / 3, "T2_by_run": t, "clean_by_run": c}
    return out


def run(first=None, second=None):
    """first: {board: row} over the default clean row; second: re-run rows of RR boards (default = the first row)."""
    r1 = {b: row() for b in IDS}
    r1.update(first or {})
    rr = {b: r1[b] for b in RR}
    rr.update(second or {})
    return r1, rr


def go(bar_, r1, rr, spread=None, floor=0.005):
    return T.verdict(IDS, bar_, spread or {b: 0.0 for b in IDS}, r1, rr, floor)


NOT_CLEAN = ([1.0] * 3, [False] * 3)


def test_nothing_changes_is_no():
    res, gf, d = go(bar(), *run())
    assert not gf and d["line_gain"]["verdict"] == "no" and d["line_gain"]["rule"].startswith("no gain rule holds")
    assert d["line_gain"]["vs"] == T.VS and res["boards_up_down_same"] == [0, 0, 5]


def test_rule2_two_rerun_boards_newly_clean_is_yes():
    _, _, d = go(bar(a=NOT_CLEAN, b=NOT_CLEAN), *run())
    assert d["rules_that_hold"] == ["rule 2"] and d["line_gain"]["verdict"] == "yes"
    assert d["newly_clean_counted"] == ["a", "b"]


def test_rule2_single_row_board_is_named_not_counted():
    _, _, d = go(bar(a=NOT_CLEAN, c=NOT_CLEAN), *run())
    assert d["newly_clean_counted"] == ["a"] and d["newly_clean_single_row_not_counted"] == ["c"]
    assert d["line_gain"]["verdict"] == "no"


def test_rule2_needs_both_rows_clean():
    _, _, d = go(bar(a=NOT_CLEAN, b=NOT_CLEAN), *run(second={"b": row(clean=False)}))
    assert d["newly_clean_counted"] == ["a"] and not d["rule2_holds"] and d["line_gain"]["verdict"] == "no"


def test_rule2_lost_on_a_single_row_board_counts():
    _, _, d = go(bar(a=NOT_CLEAN, b=NOT_CLEAN), *run(first={"d": row(clean=False)}))
    assert d["lost"] == ["d"] and not d["rule2_holds"] and d["line_gain"]["verdict"] == "no"


def test_lost_when_clean_on_the_bar_in_one_run_only():
    _, _, d = go(bar(a=NOT_CLEAN, b=NOT_CLEAN, e=([1.0] * 3, [True, False, False])), *run(second={"e": row(clean=False)}))
    assert d["lost"] == ["e"] and d["line_gain"]["verdict"] == "no"


@pytest.mark.parametrize("bad", [row(p0=False), row(t0=False), row(t1=1), {"P0_ok": True, "placer": {"status": "ok"},
                                                                          "router": {"status": "ok"}, "tiers": {}}])
def test_guard_failure_on_a_rerun_row_is_no_even_with_rule2(bad):
    _, gf, d = go(bar(a=NOT_CLEAN, b=NOT_CLEAN), *run(second={"e": bad}))
    assert list(gf) == ["re-run: e"] and d["line_gain"]["verdict"] == "no" and d["line_gain"]["rule"].startswith("guard")


def test_p0_failure_scores_zero():
    res, gf, _ = go(bar(), *run(first={"c": row(p0=False)}))
    assert "run: c" in gf and res["per_board"]["c"]["candidate_T2"] == 0.0


def test_single_row_fall_beyond_bound_is_not_decided():
    _, _, d = go(bar(a=NOT_CLEAN, b=NOT_CLEAN), *run(first={"c": row(t2=0.9)}))
    assert d["fall_single_row_board"] and d["line_gain"]["verdict"] == "not decided"


def test_fall_equal_to_the_bound_is_inside():
    _, _, d = go(bar(), *run(first={"c": row(t2=0.97)}))
    assert not d["fall_single_row_board"] and d["line_gain"]["verdict"] == "no"


def test_rerun_board_fall_is_final_and_leaves_rule2():
    r1, rr = run(first={"e": row(t2=0.9)})
    _, _, d = go(bar(a=NOT_CLEAN, b=NOT_CLEAN), r1, rr)
    assert d["fall_rerun_board_final"] and not d["fall_single_row_board"] and not d["rule3_holds"]
    assert d["line_gain"]["verdict"] == "yes" and d["rules_that_hold"] == ["rule 2"]


def test_spread_widens_the_fall_bound():
    _, _, d = go(bar(), *run(first={"c": row(t2=0.9)}), spread={**{b: 0.0 for b in IDS}, "c": 0.04})
    assert not d["fall_single_row_board"]


def test_rule1_at_the_threshold_and_just_below():
    low = bar(a=([0.9] * 3, [False] * 3))   # bar mean .98: threshold max(.005, min(.01, .005)) = .005
    r1, rr = run(first={"a": row(t2=0.925, clean=False)})
    res, _, d = go(low, r1, rr)
    assert res["rule1"]["threshold"] == 0.005 and d["rules_that_hold"] == ["rule 1"]
    r1, rr = run(first={"a": row(t2=0.924, clean=False)})
    assert go(low, r1, rr)[2]["line_gain"]["verdict"] == "no"


def test_rerun_board_counts_with_the_mean_of_its_two_rows():
    low = bar(a=([0.9] * 3, [False] * 3))
    r1, rr = run(first={"a": row(t2=0.95, clean=False)}, second={"a": row(t2=0.90, clean=False)})
    res, _, d = go(low, r1, rr)
    assert res["per_board"]["a"]["candidate_T2"] == 0.925 and d["rules_that_hold"] == ["rule 1"]


def test_rule3_counts_only_on_a_rerun_board():
    r1, rr = run()
    _, _, d = go(bar(a=([0.8] * 3, [False] * 3)), {**r1, "a": row(clean=False)}, {**rr, "a": row(clean=False)})
    assert d["up_counted"] == ["a"] and d["rule3_holds"] and "rule 3" in d["rules_that_hold"]
    _, _, d = go(bar(c=([0.8] * 3, [False] * 3)), {**r1, "c": row(clean=False)}, rr)
    assert d["up_single_row_not_counted"] == ["c"] and not d["rule3_holds"] and d["rules_that_hold"] == ["rule 1"]


def test_the_rerun_list_is_eight_boards_and_holds_the_two_edge_boards():
    assert len(T.RR) == 8 == len(set(T.RR)) and set(T.EDGE) <= set(T.RR)
