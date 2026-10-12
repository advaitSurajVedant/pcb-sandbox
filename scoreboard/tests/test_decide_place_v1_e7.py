"""scoreboard/tools/decide_place_v1_e7.py: the adapter between stored place-v1 rows and eval.compare.decide()."""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from eval import compare  # noqa: E402

_spec = importlib.util.spec_from_file_location("decide_place_v1_e7", ROOT / "scoreboard/tools/decide_place_v1_e7.py")
D = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(D)

PIN = {"name": "fr-keepout v21", "commit": "f5d8428", "eval_commit": "cce1b7c", "budget_s": 300.0, "seed": 0}
META = {"key": {"suite": "place-v1", "manifest_sha256": "ab", "placer_cap_s": 300.0, "inner_router": dict(PIN)},
        "cpus": list(range(16)), "jobs": 4}


def row(board, t2=1.0, clean=True, t3=0, p0=True):
    if not p0:
        tiers = {"evaluator": "e7", "T0_integrity_ok": False, "T1_shorts": None, "T2_legal_completion": 0.0,
                 "T3_drc_errors": None, "T4_constraint_violations": None, "T5_wl_ratio": None, "T5_vias": None,
                 "T5_runtime_s": None, "clean_pass": False, "flags": ["P0", "T0"], "detail": {}}
    else:
        tiers = {"evaluator": "e7", "T0_integrity_ok": True, "T1_shorts": 0, "T2_legal_completion": t2,
                 "T3_drc_errors": t3, "T4_constraint_violations": None, "T5_wl_ratio": 1.5, "T5_vias": 4,
                 "T5_runtime_s": 20.0, "clean_pass": clean, "flags": [], "detail": {"kicad_version": "9.0.2"}}
    return {"board": board, "scorer": "p1", "evaluator": "e7", "inner_router": dict(PIN), "P0_ok": p0, "tiers": tiers,
            "t3_kinds": {} if clean else {"clearance": t3}}


def metas(rows_a, rows_b):
    problems = []
    a = D.side_meta("A", [D.run_fields(rows_a, META, problems, "a1")], problems)
    b = D.side_meta("B", [D.run_fields(rows_b, META, problems, "b1")], problems)
    assert not problems
    return a, b


def test_rules_are_hashed_and_named():
    assert len(D.RULES) == 7 and [r.split()[0] for r in D.RULES] == [f"R{i}" for i in range(1, 8)]
    assert D.rules_sha() == D.sha("\n".join(D.RULES).encode())
    assert D.CHAMPION["runs"] == [f"grid-place-v1-p1-aa{i}-e7" for i in (1, 2, 3)]
    assert all(c["first"] == c["runs"][0] for c in D.CANDIDATES.values())
    assert "eval/compare.py" not in D.ALLOWED_EVAL_DIFF and "eval/metrics.py" not in D.ALLOWED_EVAL_DIFF


def test_void_row_is_checked_both_ways():
    good = [row("a"), row("b", p0=False)]
    assert D.void_problems("r", good) == []
    bad = row("c", p0=False)
    bad["tiers"]["T0_integrity_ok"] = True  # a P0 failure decide() would read as a passing board
    assert len(D.void_problems("r", [bad])) == 1
    bad2 = row("d", p0=False)
    bad2["tiers"]["T2_legal_completion"] = 0.4
    assert len(D.void_problems("r", [bad2])) == 1
    flagged = row("e")
    flagged["tiers"]["flags"] = ["P0"]
    assert len(D.void_problems("r", [flagged])) == 1
    void = compare.board_value([good[1]["tiers"]])
    assert void["T0"] is False and void["T2"] == 0.0 and void["clean"] == 0.0  # decide() reads it as void


def test_adapter_gives_decides_six_names_and_stops_on_a_foreign_row():
    problems = []
    f = D.run_fields([row("a"), row("b", p0=False)], META, problems, "r")
    assert not problems and set(f) == set(compare._SAME)
    assert f["evaluator"] == "e7" and f["suite"] == "place-v1" and f["suite_sha256"] == "ab"
    assert f["budget"] == {"inner_router": PIN, "placer_cap_s": 300.0} and f["kicad_version"] == "9.0.2"
    assert f["hardware"] == {"pinned_cpus": 16, "jobs": 4}
    other = row("c")
    other["inner_router"] = dict(PIN, commit="0000000")
    D.run_fields([other], META, problems, "r2")
    assert len(problems) == 1 and "pin" in problems[0]
    e6 = row("d")
    e6["evaluator"] = "e6"
    D.run_fields([row("a"), e6], META, problems, "r3")
    assert len(problems) == 2
    D.side_meta("X", [f, dict(f, suite_sha256="cd")], problems)
    assert len(problems) == 3 and "differ among themselves" in problems[2]


def test_condition_5_is_a_real_comparison_through_the_adapter():
    a_rows, b_rows = [row("a"), row("b")], [row("a", t2=0.5, clean=False, t3=2), row("b")]
    a, b = metas(a_rows, b_rows)
    ok = D.reading(compare, D.tier_rows(a_rows), D.tier_rows(b_rows), a, b)
    assert ok["conditions"]["5_same_conditions"] and ok["numbers"]["5"]["mismatch"] == []
    other = dict(b, suite_sha256="zz")
    bad = D.reading(compare, D.tier_rows(a_rows), D.tier_rows(b_rows), a, other)
    assert bad["word"] == "INCONCLUSIVE" and bad["numbers"]["5"]["mismatch"] == ["suite_sha256"]
    # the stored meta.json alone would compare nothing: all six names are missing on both sides
    assert not [k for k in compare._SAME if k in META]


def test_words_roles_and_seeds():
    boards = [f"b{i}" for i in range(12)]
    # champion: 3 seeds a board, b0..b3 clean on every seed, the rest incomplete or void
    b_rows = [row(b, t2=1.0 if i < 4 else 0.6, clean=i < 4, t3=0 if i < 4 else 3, p0=i < 10)
              for _ in range(3) for i, b in enumerate(boards)]
    a1 = [row(b) for b in boards]
    a2 = [row(b, clean=b != "b2", t3=0 if b != "b2" else 1) for b in boards]  # second run: b2 not clean
    a, b = metas(a1, b_rows)
    one = D.reading(compare, D.tier_rows(a1), D.tier_rows(b_rows), a, b)
    assert one["word"] == "PROMOTE" and one["word_as_guard"] == "INCONCLUSIVE" and all(one["conditions"].values())
    assert "needs the dev suite" in one["reason_as_guard"]
    assert one["numbers"]["4"]["B_clean_on_every_seed"] == ["b0", "b1", "b2", "b3"]
    assert one["seeds_of_A_per_board"] == [1]
    both = D.reading(compare, D.tier_rows(a1 + a2), D.tier_rows(b_rows), a, b)
    assert both["word"] == "REJECT" and both["word_as_guard"] == "REJECT"
    assert both["numbers"]["4"]["of_them_not_clean_for_A"] == ["b2"] and both["seeds_of_A_per_board"] == [2]
    assert both["conditions"]["4_no_regression"] is False
    # a void row on the candidate's side is condition 1
    a3 = [row(b, p0=b != "b7") for b in boards]
    v = D.reading(compare, D.tier_rows(a3), D.tier_rows(b_rows), a, b)
    assert v["word"] == "REJECT" and v["numbers"]["1"]["A_boards_with_T0_false_or_T1_not_0"] == ["b7"]
    loaded = {"x": (a2, META, "s")}
    d = D.cond4_detail(["b2"], ["x"], loaded)
    assert d == [{"board": "b2", "A_rows": [{"run": "x", "P0_ok": True, "clean": False, "T2": 1.0, "T3": 1,
                                              "t3_kinds": {"clearance": 1}}]}]


def test_no_row_is_read_before_the_rules_file(tmp_path):
    rep, problems = D.build(tmp_path)  # no rules file under this root
    assert rep is None and len(problems) == 1 and "rules are not fixed" in problems[0]


def test_published_report_is_what_the_tool_builds():
    stored = ROOT / f"{D.STEM}.json"
    if not stored.exists() or not (ROOT / "runs/eval" / D.CHAMPION["runs"][0]).exists():
        pytest.skip("the report or the stored runs are not on this machine")
    rep, problems = D.build()
    if problems:
        pytest.skip(f"the tool stops in this tree: {problems[0][:120]}")
    old = json.loads(stored.read_text())
    for k in ("tree",):
        rep.pop(k), old.pop(k)
    assert json.loads(json.dumps(rep)) == old
    assert (ROOT / f"{D.STEM}.md").read_text() == D.render(json.loads(stored.read_text()))
