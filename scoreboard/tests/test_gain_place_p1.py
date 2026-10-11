"""scoreboard/tools/gain_place_p1.py: the guard and the three Gain rules on made-up rows (pcb-66e). No stored run is read."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import gain_place_p1 as g  # noqa: E402

IDS = ["a", "b", "c", "d"]


def row(t2=1.0, clean=True, p0=True, t0=True, t1=0):
    return {"P0_ok": p0, "tiers": {"T0_integrity_ok": t0, "T1_shorts": t1, "T2_legal_completion": t2,
                                   "clean_pass": clean}}


def bar(vals, clean=None):
    clean = clean or {}
    return {b: {"T2": sum(v) / len(v), "T2_by_run": list(v), "clean_by_run": clean.get(b, [False] * len(v))}
            for b, v in vals.items()}


def runs(per_board):
    """per_board: {board: [row, row, row]} -> one {board: row} per run."""
    return [{b: per_board[b][i] for b in per_board} for i in range(3)]


SPREAD = {b: 0.0 for b in IDS}


def test_row_readers():
    assert g.t2(row(0.8, p0=False)) == 0.0 and g.t2(row(0.8)) == 0.8 and g.t2({"P0_ok": True}) == 0.0
    assert not g.clean(row(p0=False)) and g.clean(row()) and not g.clean(row(clean=False))
    assert g.fails(row()) == [] and g.fails(row(p0=False)) == ["P0"] and g.fails(row(t1=2)) == ["T1"]
    assert g.fails({"P0_ok": True}) == ["T0"] and g.fails(row(t0=None)) == ["T0"]


def test_rule1_alone_and_its_threshold():
    b = bar({x: [0.9, 0.9, 0.9] for x in IDS})                       # bar mean .9: threshold min(.01, .025) = .01
    c = runs({x: [row(0.91, clean=False)] * 3 for x in IDS})
    res = g.gain(IDS, b, SPREAD, c, 0.005)
    assert res["rule1"]["threshold"] == 0.01 and res["rule1"]["holds"] and res["rules_that_hold"] == ["rule 1"]
    assert res["line_gain"]["verdict"] == "yes" and res["line_gain"]["vs"] == g.VS
    c = runs({x: [row(0.909, clean=False)] * 3 for x in IDS})
    assert g.gain(IDS, b, SPREAD, c, 0.005)["line_gain"] == {"verdict": "no", "rule": "no gain rule holds", "vs": g.VS}
    b = bar({x: [0.99, 0.99, 0.99] for x in IDS})                    # a quarter of what is left = .0025: the floor wins
    c = runs({x: [row(0.9951, clean=False)] * 3 for x in IDS})
    res = g.gain(IDS, b, SPREAD, c, 0.005)
    assert res["rule1"]["threshold"] == 0.005 and res["rule1"]["holds"]
    assert g.gain(IDS, b, SPREAD, c, 0.006)["rule1"]["holds"] is False


def test_guard_beats_every_rule():
    b = bar({x: [0.5, 0.5, 0.5] for x in IDS})
    for bad in (row(1.0, t1=1), row(1.0, t0=False), row(1.0, p0=False)):
        per = {x: [row()] * 3 for x in IDS}
        per["c"] = [row(), bad, row()]
        res = g.gain(IDS, b, SPREAD, runs(per), 0.005)
        assert res["rule1"]["holds"] and not res["guard_holds"] and list(res["guard_failures"]) == ["run 2: c"]
        assert res["line_gain"]["verdict"] == "no" and res["line_gain"]["rule"].startswith("guard")


def test_rule2_needs_3_of_3_and_reads_any_run_of_the_bar():
    b = bar({x: [1.0, 1.0, 1.0] for x in IDS}, {"c": [False, True, False]})
    per = {"a": [row()] * 3, "b": [row()] * 3, "c": [row()] * 3, "d": [row(clean=False)] * 3}
    res = g.gain(IDS, b, SPREAD, runs(per), 0.005)
    assert res["rule2"]["clean_on_candidate_3_of_3_not_on_bar_in_any_run"] == ["a", "b"] and res["rule2"]["holds"]
    assert res["rules_that_hold"] == ["rule 2"] and res["line_gain"]["verdict"] == "yes"
    per["b"] = [row(), row(clean=False), row()]                      # 2 of 3 is not clean
    res = g.gain(IDS, b, SPREAD, runs(per), 0.005)
    assert res["rule2"]["clean_on_candidate_3_of_3_not_on_bar_in_any_run"] == ["a"] and not res["rule2"]["holds"]
    assert res["rule2"]["candidate_clean_flips"] == ["b"]
    per["b"], per["c"] = [row()] * 3, [row(), row(), row(clean=False)]   # the bar's one clean run of c counts as lost
    res = g.gain(IDS, b, SPREAD, runs(per), 0.005)
    assert res["rule2"]["clean_on_bar_in_any_run_not_on_candidate_3_of_3"] == ["c"] and not res["rule2"]["holds"]
    assert res["line_gain"]["verdict"] == "no"


def test_rule3_rise_and_fall_bound():
    b = bar({"a": [0.5, 0.5, 0.5], "b": [1.0, 1.0, 1.0], "c": [1.0, 1.0, 1.0], "d": [1.0, 1.0, 1.0]})
    per = {"a": [row(0.6, clean=False)] * 3, "b": [row(0.97, clean=False)] * 3, "c": [row(clean=False)] * 3,
           "d": [row(clean=False)] * 3}
    res = g.gain(IDS, b, SPREAD, runs(per), 0.005)                   # a up .10; b down .03 = the bound, not beyond
    assert res["rule3"]["up_boards"] == ["a"] and res["rule3"]["fall_beyond_bound"] == [] and res["rule3"]["holds"]
    assert res["rule3"]["falls_inside_bound_board_fall_bound"] == [["b", 0.03, 0.03]]
    per["b"] = [row(0.96, clean=False)] * 3                          # beyond .03: no verdict
    res = g.gain(IDS, b, SPREAD, runs(per), 0.005)
    assert res["rule3"]["fall_beyond_bound"] == [["b", 0.04, 0.03]] and not res["rule3"]["holds"]
    assert res["line_gain"]["verdict"] == "not decided"
    res = g.gain(IDS, b, dict(SPREAD, b=0.02), runs(per), 0.005)     # 3 x spread = .06 is the bound now
    assert res["rule3"]["fall_beyond_bound"] == [] and res["rule3"]["holds"]
    per["a"] = [row(0.7, clean=False), row(0.55, clean=False), row(0.55, clean=False)]   # mean .6, one run alone
    res = g.gain(IDS, b, dict(SPREAD, b=0.02), runs(per), 0.005)
    assert res["rule3"]["up_by_.10_or_more"] == 1 and res["rule3"]["up_in_each_run_alone"] == 0


def test_p0_failure_row_scores_0_and_marked_rows_drop_by_row():
    b = bar({"a": [0.0, 0.0, 0.0], "b": [0.8, 0.9, 0.8], "c": [1.0, 1.0, 1.0], "d": [1.0, 1.0, 1.0]})
    per = {"a": [row()] * 3, "b": [row(0.9, clean=False), row(0.9, clean=False), row(0.6, clean=False)],
           "c": [row(clean=False)] * 3, "d": [row(clean=False)] * 3}
    res = g.gain(IDS, b, SPREAD, runs(per), 0.005, [set(), {"b"}, set()], [set(), set(), {"b"}])
    assert res["per_board"]["a"]["diff"] == 1.0 and res["per_board"]["b"]["candidate_T2"] == 0.8
    # all rows: a +1, b .8 - .833333; without the marked rows: a +1, b .9 - .8; boards with no marked row: a, c, d
    assert res["rule1"]["rise"] == round((1.0 + 0.8 - 2.5 / 3) / 4, 6)
    assert res["rule1"]["rise_without_marked_rows"] == round((1.0 + 0.1) / 4, 6)
    assert res["rule1"]["boards_with_no_marked_row"] == 3
    assert res["rule1"]["rise_over_boards_with_no_marked_row"] == round(1.0 / 3, 6)
    only = g.gain(IDS, b, SPREAD, runs(per), 0.005, only={"b", "c", "d"})
    assert only["n"] == 3 and "a" not in only["per_board"] and only["rule3"]["up_boards"] == []
