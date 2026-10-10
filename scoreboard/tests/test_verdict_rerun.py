"""scoreboard/tools/verdict_rerun.py: the Use values, the three Gain rules, never-a-gain and the overall rule A."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
from eval import compare  # noqa: E402
import verdict_rerun as V  # noqa: E402


def row(board, t2, clean=False, t0=True, t1=0, error=False, rounds=3):
    tiers = {"T0_integrity_ok": t0, "T1_shorts": None if error else t1, "T2_legal_completion": None if error else t2,
             "T3_drc_errors": None if error else (0 if clean else 4), "clean_pass": clean and not error,
             "flags": ["error"] if error else ([] if clean else ["T3"]),
             "detail": {"error": "DRCError: legal-completion pruning did not converge"} if error
             else {"required": 100, "unconnected_legal": round(100 * (1 - t2)), "deleted_copper": 2, "prune_rounds": rounds}}
    return {"board": board, "seed": 0, "status": "ok", "runtime_s": 10.0, "tiers": tiers}


def bar_board(board, t2, spread=0.0, clean_runs=0, group="real", t0=True, shorts=0):
    return {"board": board, "group": group, "T2": t2, "T2_spread": spread, "clean_runs": clean_runs, "T0_ok": t0,
            "T1_shorts": shorts, "T1_by_run": [shorts] * 3, "clean_by_run": [clean_runs == 3] * 3}


def entries(bar_boards, first, rr):
    bar = {"n_runs": 3, "boards": bar_boards}
    return V.board_entries(bar, {r["board"]: r for r in first}, {r["board"]: r for r in rr}, compare)


def test_a_rise_counts_only_if_both_runs_show_it():
    e = entries([bar_board("a", 0.80), bar_board("b", 0.80)],
                [row("a", 1.0), row("b", 1.0)], [row("a", 0.81), row("b", 0.95)])
    a, b = e
    assert a["first_run"]["a_up"] and not a["rise"] and not a["rise_010"] and a["counted"] == []
    assert abs(a["use_T2"] - 0.905) < 1e-9
    assert b["rise"] and b["rise_010"] and b["counted"] == ["rise", "rise_010"]


def test_threshold_is_three_spreads_when_that_is_larger():
    e = entries([bar_board("a", 0.80, spread=0.05)], [row("a", 0.94)], [])[0]
    assert abs(e["threshold"] - 0.15) < 1e-9 and not e["changed_first_run"] and e["counted"] == []


def test_became_clean_needs_both_runs_and_a_never_clean_champion():
    e = entries([bar_board("a", 0.98), bar_board("b", 0.98), bar_board("c", 1.0, clean_runs=2),
                 bar_board("d", 1.0, clean_runs=3), bar_board("e", 1.0, clean_runs=3)],
                [row("a", 1.0, True), row("b", 1.0, True), row("c", 1.0, True), row("d", 1.0, False), row("e", 1.0, False)],
                [row("a", 1.0, True), row("b", 0.99, False), row("d", 1.0, True), row("e", 1.0, False)])
    by = {x["board"]: x for x in e}
    assert by["a"]["became_clean"] and not by["b"]["became_clean"]
    assert not by["c"]["became_clean"] and not by["c"]["changed_first_run"]      # champion clean in 2 of 3: never counts
    assert by["d"]["mixed_clean"] and not by["d"]["became_unclean"]
    assert by["e"]["became_unclean"]


def test_an_error_row_in_either_run_is_a_new_t0_failure_and_counts_zero():
    e = entries([bar_board("a", 0.60)], [row("a", 0.0, error=True)], [row("a", 0.88, rounds=29)])[0]
    assert e["new_T0"] and e["first_run"]["c"] and not e["new_T1"]
    assert e["runs"][0]["T2"] == 0.0 and not e["runs"][0]["T2_measured"] and e["runs"][0]["error"]
    assert abs(e["use_T2"] - 0.44) < 1e-9 and not e["rise"] and not e["fall"]
    short = entries([bar_board("s", 1.0)], [row("s", 1.0, t1=0)], [row("s", 1.0, t1=2)])[0]
    assert short["new_T1"] and not short["new_T0"]
    old = entries([bar_board("s", 1.0, shorts=1)], [row("s", 1.0, t1=2)], [row("s", 1.0, t1=2)])[0]
    assert not old["new_T1"]                                                     # the bar already had shorts


def test_gain_rules_and_never_a_gain():
    bars = [bar_board(f"b{i}", 0.90) for i in range(4)]
    first = [row("b0", 1.0, True), row("b1", 1.0, True), row("b2", 0.90), row("b3", 0.90)]
    rr = [row("b0", 1.0, True), row("b1", 1.0, True)]
    es = entries(bars, first, rr)
    g = V.gain(es, 0.005)
    assert abs(g["needed"] - 0.01) < 1e-9 and abs(g["diff"] - 0.05) < 1e-9
    assert g["rules"] == {"1_mean_T2": True, "2_became_clean": True, "3_rise_010": True}
    nv = V.never_items({"dev-v2": es}, [], None)
    assert V.line_gain(g, nv)["verdict"] == "yes"
    es2 = entries(bars, first[:3] + [row("b3", 0.0, error=True)], rr + [row("b3", 0.90)])
    g2, nv2 = V.gain(es2, 0.005), V.never_items({"dev-v2": es2}, [], None)
    lg = V.line_gain(g2, nv2)
    assert nv2["new_T0_failures"] == ["dev-v2:b3"] and lg["verdict"] == "no" and lg["rule"].startswith("never a gain")
    assert set(lg) == {"verdict", "rule", "vs"}
    flat = entries(bars, [row(f"b{i}", 0.905) for i in range(4)], [])
    assert V.line_gain(V.gain(flat, 0.005), V.never_items({"dev-v2": flat}, [], None))["rule"].startswith("none")


def test_needed_gain_near_the_top_is_the_noise_floor():
    es = entries([bar_board("a", 0.99)], [row("a", 0.99)], [])
    assert abs(V.gain(es, 0.005)["needed"] - 0.005) < 1e-9          # a quarter of what is left is .0025: the floor wins


def test_synthetic_guard():
    syn = entries([bar_board("s", 1.0, clean_runs=3, group="synthetic")], [row("s", 0.99, False)], [row("s", 0.99, False)])
    nv = V.never_items({"dev-v1": syn}, syn, 0.005)
    assert nv["synthetic_fall"] and abs(nv["synthetic"]["diff"] + 0.01) < 1e-9
    ok = entries([bar_board("s", 1.0, clean_runs=3, group="synthetic")], [row("s", 0.996, True)], [])
    assert not V.never_items({"dev-v1": ok}, ok, 0.005)["synthetic_fall"]


def test_overall_rule_a():
    assert V.overall({"dev-v2": {"decision": "promote"}, "dev-v1": {"decision": "inconclusive"}}).startswith("promote, pending")
    assert V.overall({"dev-v2": {"decision": "promote"}, "dev-v1": {"decision": "reject"}}).startswith("no promote")
    assert V.overall({"dev-v2": {"decision": "reject"}, "dev-v1": {"decision": "inconclusive"}}) == "reject"
