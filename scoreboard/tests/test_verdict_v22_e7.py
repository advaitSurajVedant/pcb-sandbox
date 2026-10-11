"""scoreboard/tools/verdict_v22_e7.py: the reading rules R4 to R7 on made-up rows, and the order of its steps."""
import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _load():
    sys.path.insert(0, str(ROOT / "scoreboard/tools"))
    spec = importlib.util.spec_from_file_location("_verdict_v22_e7_t", ROOT / "scoreboard/tools/verdict_v22_e7.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


M = _load()
SIX0 = M.SIX[0]


class Cmp:
    @staticmethod
    def board_value(ts):
        t = ts[0]
        return {"T2": t["T2"], "clean": 1.0 if t["clean"] else 0.0, "T0": t.get("T0", True), "T1": t.get("T1", 0),
                "T3": 0, "flags": []}


def bar_board(name, t2, spread=0.0, clean_runs=0):
    return {"board": name, "group": "real", "T2": t2, "T2_spread": spread, "clean_runs": clean_runs, "T0_ok": True,
            "T1_by_run": [0, 0, 0], "clean_by_run": [clean_runs == 3] * 3}


def row(name, t2, clean=False, **kw):
    return {"board": name, "tiers": {"T2": t2, "clean": clean, **kw}}


def entries(bar_boards, first, second=()):
    bar = {"n_runs": 3, "boards": bar_boards}
    return M.VR.board_entries(bar, {r["board"]: r for r in first}, {r["board"]: r for r in second}, Cmp)


def test_fall_list_takes_first_rows_beyond_the_threshold_and_never_the_six():
    bars = [bar_board("a", 0.9), bar_board("b", 0.9), bar_board("c", 0.9, spread=0.02), bar_board(SIX0, 0.9)]
    es = entries(bars, [row("a", 0.86), row("b", 0.87), row("c", 0.85), row(SIX0, 0.5)])
    # a: -0.04 beyond 0.03; b: exactly -0.03 is not "more than"; c: -0.05 inside 3 x 0.02; the treated board never
    assert M.fall_list(es) == ["a"]


def test_one_row_board_cannot_become_clean_or_rise():
    bars = [bar_board("a", 0.8), bar_board("b", 0.8)]
    es = M.single_row_rule(entries(bars, [row("a", 1.0, clean=True), row("b", 1.0, clean=True)], [row("b", 1.0, clean=True)]))
    a, b = es
    assert not a["became_clean"] and not a["rise"] and not a["rise_010"] and a["counted"] == []
    assert a["one_row"] == {"rise": True, "clean_where_bar_never": True, "not_clean_where_bar_always": False}
    assert b["became_clean"] and b["rise"] and b["rise_010"]          # two rows: confirmed, counts


def test_rule_2_is_blocked_by_a_one_row_board_that_lost_clean():
    bars = [bar_board("a", 0.8), bar_board("b", 0.8), bar_board("c", 1.0, clean_runs=3)]
    two = [row("a", 1.0, clean=True), row("b", 1.0, clean=True)]
    ok = M.single_row_rule(entries(bars, two + [row("c", 1.0, clean=True)], two))
    assert M.gain_v22(ok, 0.005)["rules"]["2_became_clean"]
    lost = M.single_row_rule(entries(bars, two + [row("c", 0.99, clean=False)], two))
    g = M.gain_v22(lost, 0.005)
    assert not g["rules"]["2_became_clean"] and g["one_row_not_clean_where_bar_always"] == ["c"]
    assert g["became_unclean"] == []                                   # listed apart, not as a confirmed loss


def test_rule_1_needs_the_larger_of_floor_and_a_hundredth():
    bars = [bar_board("a", 0.9), bar_board("b", 0.9)]
    g = M.gain_v22(M.single_row_rule(entries(bars, [row("a", 0.915), row("b", 0.9)])), 0.005)
    assert abs(g["needed"] - 0.01) < 1e-12 and not g["rules"]["1_mean_T2"]        # +0.0075
    g = M.gain_v22(M.single_row_rule(entries(bars, [row("a", 0.92), row("b", 0.9)])), 0.005)
    assert g["rules"]["1_mean_T2"]                                                # +0.0100


def test_rule_3_needs_two_rows_and_no_fall():
    bars = [bar_board("a", 0.8), bar_board("b", 0.9)]
    up2 = [row("a", 0.95)]
    g = M.gain_v22(M.single_row_rule(entries(bars, up2 + [row("b", 0.9)], up2)), 0.005)
    assert g["rules"]["3_rise_010"]
    g = M.gain_v22(M.single_row_rule(entries(bars, up2 + [row("b", 0.9)])), 0.005)
    assert not g["rules"]["3_rise_010"]                                            # one row: not confirmed
    down2 = [row("b", 0.8)]
    g = M.gain_v22(M.single_row_rule(entries(bars, up2 + down2, up2 + down2)), 0.005)
    assert not g["rules"]["3_rise_010"] and g["fall"] == ["b"]


def test_a_rule_text_changed_after_the_hash_is_a_problem(monkeypatch):
    if not (M.SCR / "rules-hash.json").exists():
        pytest.skip("runs/ is not here")
    probs: list = []
    M.need_rules(probs)
    assert probs == []
    monkeypatch.setattr(M, "READING_RULES", M.READING_RULES + "R12. one more rule\n")
    M.need_rules(probs)
    assert any("reading_rules_sha256" in p for p in probs)


def test_no_step_runs_before_the_rules_are_hashed(monkeypatch, tmp_path):
    monkeypatch.setattr(M, "SCR", tmp_path)
    probs: list = []
    M.need_rules(probs)
    assert probs and "rules-hash.json is missing" in probs[0]


def test_verdict_opens_no_second_row_before_the_fall_list(monkeypatch, tmp_path):
    if not (M.SCR / "rules-hash.json").exists() or not (ROOT / "runs/eval" / M.FIRST).exists():
        pytest.skip("runs/ is not here")
    shutil.copy(M.SCR / "rules-hash.json", tmp_path / "rules-hash.json")
    monkeypatch.setattr(M, "SCR", tmp_path)
    monkeypatch.setattr(M, "second_rows", lambda *a, **k: pytest.fail("a second row was opened"))
    probs: list = []
    res = M.compute("verdict", probs)
    assert any("falls.json is missing" in p for p in probs) and "line_gain" not in res
    json.dumps(res["falls"])
