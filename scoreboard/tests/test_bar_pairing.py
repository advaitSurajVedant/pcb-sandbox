"""scoreboard/tools/bar_pairing.py: rule texts, merged run summaries and the re-run rule's changed boards."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest

MAIN = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(MAIN))
from eval import compare  # noqa: E402

_spec = importlib.util.spec_from_file_location("bar_pairing", MAIN / "scoreboard/tools/bar_pairing.py")
bp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bp)

META = {"candidate": "x", "evaluator": "e5", "suite": "dev-v2", "suite_version": "dev-v2", "suite_sha256": "s",
        "budget": {"wall_s_per_board": 300}, "hardware": "h", "kicad_version": "9.0.8"}


def tiers(t2=1.0, clean=True, t0=True, t1=0, flags=()):
    return {"T0_integrity_ok": t0, "T1_shorts": t1, "T2_legal_completion": t2, "T3_drc_errors": 0,
            "T4_constraint_violations": 0, "T5_wl_ratio": 1.0, "T5_vias": 0, "T5_runtime_s": 1.0,
            "clean_pass": clean, "flags": list(flags)}


def row(board, **kw):
    return {"board": board, "seed": 0, "status": "ok", "runtime_s": 1.0, "input_sha256": "i" + board,
            "tiers": tiers(**kw)}


def bar_board(t2=0.9, spread=0.0, clean_runs=0, board="b"):
    return {"board": board, "group": "real", "input_sha256": "i" + board, "T2": t2, "T2_spread": spread,
            "clean_runs": clean_runs, "T0_ok": True}


def why(bar, **kw):
    return bp.reasons(bar, compare.board_value([tiers(**kw)]), 3)[0]


def test_same_fields_are_the_evaluators():
    assert bp.SAME == tuple(compare._SAME)


def test_rule_a_threshold_is_strict_and_two_sided():
    b = bar_board(t2=0.90, spread=0.0)
    assert why(b, t2=0.93, clean=False) == []        # exactly .03 is not "more than"
    assert why(b, t2=0.931, clean=False) == ["a"]
    assert why(b, t2=0.869, clean=False) == ["a"]    # a fall counts too
    assert why(b, t2=0.871, clean=False) == []
    wide = bar_board(t2=0.90, spread=0.02)           # threshold 3 x .02 = .06
    assert why(wide, t2=0.95, clean=False) == []
    assert why(wide, t2=0.961, clean=False) == ["a"]


def test_rule_b_only_against_all_or_no_clean_champion_runs():
    assert why(bar_board(t2=1.0, clean_runs=0), t2=1.0, clean=True) == ["b"]
    assert why(bar_board(t2=1.0, clean_runs=3), t2=1.0, clean=False) == ["b"]
    assert why(bar_board(t2=1.0, clean_runs=3), t2=1.0, clean=True) == []
    assert why(bar_board(t2=1.0, clean_runs=0), t2=1.0, clean=False) == []
    for mixed in (1, 2):                             # never became clean or became unclean
        assert why(bar_board(t2=1.0, clean_runs=mixed), t2=1.0, clean=True) == []
        assert why(bar_board(t2=1.0, clean_runs=mixed), t2=1.0, clean=False) == []


def test_rule_c_t0_t1_and_error_rows():
    b = bar_board(t2=0.9, clean_runs=0)
    assert why(b, t2=0.9, clean=False, t1=2) == ["c"]
    assert why(b, t2=0.9, clean=False, t0=False) == ["c"]
    # an evaluator error row: integrity field true, flag "error", no T1/T2: T0 failure with T2 = 0
    err = {"T0_integrity_ok": True, "T1_shorts": None, "T2_legal_completion": None, "T3_drc_errors": None,
           "clean_pass": False, "flags": ["error"]}
    got, nums = bp.reasons(b, compare.board_value([err]), 3)
    assert got == ["a", "c"] and nums["cand_T2"] == 0.0 and nums["cand_T0"] is False


def write_run(p, boards, meta=None, **kw):
    rows = [row(b, **kw) for b in boards]
    p.write_text(json.dumps({"meta": dict(META) | (meta or {}), "rows": rows, "aggregate": compare.aggregate(rows)}))
    return p


def test_merge_keeps_rows_in_run_order_and_checks_sha(tmp_path):
    ps = [write_run(tmp_path / f"r{i}.json", ["a", "b"], t2=0.8 + i / 10, clean=False) for i in range(3)]
    shas = [hashlib.sha256(p.read_bytes()).hexdigest() for p in ps]
    doc, count = bp.merge_runs(ps, shas, per_board=3)
    assert len(doc["rows"]) == 6 and count == {"a": 3, "b": 3}
    assert [m["sha256"] for m in doc["meta"]["merged_from"]] == shas
    assert [r["tiers"]["T2_legal_completion"] for r in doc["rows"]] == [0.8, 0.8, 0.9, 0.9, 1.0, 1.0]
    # the evaluator's board rule averages the three rows: this is the bar
    assert compare.aggregate(doc["rows"])["mean_T2"] == pytest.approx(0.9)
    with pytest.raises(SystemExit, match="expected"):
        bp.merge_runs(ps, [shas[1], shas[0], shas[2]], per_board=3)


def test_merge_refuses_other_conditions_and_other_boards(tmp_path):
    a = write_run(tmp_path / "a.json", ["a", "b"])
    with pytest.raises(SystemExit, match="kicad_version"):
        bp.merge_runs([a, write_run(tmp_path / "k.json", ["a", "b"], meta={"kicad_version": "10"})])
    with pytest.raises(SystemExit, match="not in the first run"):
        bp.merge_runs([a, write_run(tmp_path / "c.json", ["a", "c"])])
    with pytest.raises(SystemExit, match="do not have 2 rows"):
        bp.merge_runs([a, write_run(tmp_path / "s.json", ["a"])], per_board=2)
    doc, count = bp.merge_runs([a, write_run(tmp_path / "s2.json", ["a"])])  # a re-run of a subset
    assert count == {"a": 2, "b": 1}


def test_bar_mismatches(tmp_path):
    ps = [write_run(tmp_path / f"r{i}.json", ["a"], t2=0.8 + i / 10, clean=(i == 0)) for i in range(3)]
    doc, _ = bp.merge_runs(ps, per_board=3)
    bar = {"n_runs": 3, "boards": [bar_board(t2=0.9, clean_runs=1, board="a")]}
    assert bp.bar_mismatches(doc["rows"], bar, compare) == []
    bar["boards"][0]["clean_runs"] = 2
    assert bp.bar_mismatches(doc["rows"], bar, compare) == ["a"]


DESC = "\n".join(["Goal: g", "", "PAIRING, fixed here before.", "- pair line", "",
                  "RE-RUN RULE, fixed here before.", "- rule line", "", "Step 2 (this referee step, x):", "1. do"])


def test_rule_texts_and_draft():
    pairing, rerun = bp.rule_texts(DESC)
    assert pairing == "PAIRING, fixed here before.\n- pair line"
    assert rerun == "RE-RUN RULE, fixed here before.\n- rule line"
    text = bp.draft_text({"id": "pcb-x", "updated_at": "t"}, pairing, rerun, "title")
    assert bp.holds_rules(text, pairing, rerun)
    assert not bp.holds_rules(text, pairing, rerun + " changed")
    with pytest.raises(SystemExit, match="expected one line"):
        bp.rule_texts(DESC.replace("RE-RUN RULE, fixed here", "RE-RUN RULE"))


ONE = "\n".join(["LINE: x", "", "RULE, fixed here before any row is read:", "- Bar: b", "  more bar",
                 "- Re-run set, fixed now: six boards,", "  once each. No other re-run.", "- Two verdicts", "",
                 "REPORT (scoreboard/reports/):", "- lines"])


def test_rule_texts_one_block_layout():
    pairing, rerun = bp.rule_texts(ONE)
    assert pairing == "\n".join(ONE.splitlines()[2:8])            # the whole block, unchanged, without the blank end
    assert rerun == "- Re-run set, fixed now: six boards,\n  once each. No other re-run."
    assert rerun in pairing
    text = bp.draft_text({"id": "pcb-x", "updated_at": "t"}, pairing, rerun, "title")
    assert bp.holds_rules(text, pairing, rerun) and bp.H_PAIRING in text and bp.H_RERUN in text
    with pytest.raises(SystemExit, match="expected one line"):
        bp.rule_texts(ONE.replace("- Re-run set, fixed now", "- Re-run set"))
    with pytest.raises(SystemExit, match="expected one line"):
        bp.rule_texts(ONE.replace("REPORT (", "Report ("))
    assert bp.rule_texts(DESC)[0].startswith("PAIRING")           # the two-block layout still wins when present


def test_changed_for_suite(tmp_path):
    bar = {"n_runs": 3, "suite_sha256": "s",
           "boards": [bar_board(t2=0.9, board="a"), bar_board(t2=1.0, clean_runs=3, board="b"),
                      bar_board(t2=1.0, clean_runs=2, board="c")]}
    rows = [row("a", t2=0.95, clean=False), row("b", t2=1.0, clean=False), row("c", t2=1.0, clean=False)]
    cand = {"meta": dict(META), "rows": rows, "aggregate": compare.aggregate(rows)}
    changed, info, problems = bp.changed_for_suite("dev-v2", bar, cand, compare)
    assert problems == []
    assert [(c["board"], c["reason"]) for c in changed] == [("a", ["a"]), ("b", ["b"])]
    assert info["boards"] == 3 and info["mixed_clean_bar_boards"] == 1
    cand["rows"] = rows[:2]
    assert "board sets differ" in bp.changed_for_suite("dev-v2", bar, cand, compare)[2][0]
