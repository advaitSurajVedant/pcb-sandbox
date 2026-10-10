"""Gain-rule logic of scoreboard/tools/fr250_e5.py on hand-made per-board tables (no runs needed)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import fr250_e5 as F  # noqa: E402


def row(board, old, r1, r2, spread=0.0, old_clean=False, clean_runs=0, old_t0=True, t0=(True, True), old_t1=0,
        t1=(0, 0)):
    new = (r1 + r2) / 2
    return {"board": board, "old_T2": old, "new_T2": new, "new_T2_by_run": [r1, r2], "diff": new - old,
            "v16_spread": spread, "threshold": max(0.03, 3 * spread), "old_clean": old_clean,
            "new_clean_runs": clean_runs, "new_runs": 2, "old_T0_ok": old_t0, "new_T0_ok_by_run": list(t0),
            "old_T1": old_t1, "new_T1_by_run": list(t1)}


def base(n=10, t2=0.8):
    return [row(f"b{i}", t2, t2, t2) for i in range(n)]


def test_no_change_is_no_gain():
    j = F.judge(base(), 0.005)
    assert not j["gain"] and j["rule"] == "no Gain rule met" and j["needed"] == 0.01


def test_rule1_mean_and_needed_near_the_top():
    t = base()
    t[0] = row("b0", 0.8, 0.9, 0.92, spread=0.2)          # +0.11 on one of 10 boards: mean +0.011
    j = F.judge(t, 0.005)
    assert j["gain"] and j["rules_met"][0].startswith("rule 1") and j["wins"] == []   # 0.11 < 3 x 0.2
    assert F.judge(base(4, 0.99), 0.005)["needed"] == 0.005                           # quarter of what is left < floor


def test_new_short_or_t0_failure_is_never_a_gain():
    t = base()
    t[0] = row("b0", 0.5, 1.0, 1.0)
    t[1] = row("b1", 0.8, 0.8, 0.8, t1=(0, 1))
    j = F.judge(t, 0.005)
    assert j["rule1"] and j["rule3"] and not j["gain"] and j["new_T1_failures"] == ["b1"]
    t[1] = row("b1", 0.8, 0.8, 0.0, t0=(True, False))
    j = F.judge(t, 0.005)
    assert not j["gain"] and j["new_T0_failures"] == ["b1"] and j["rule"].startswith("a new T0")


def test_rule2_needs_both_runs_clean_and_none_unclean():
    t = base(40, 1.0)
    t[0], t[1] = row("b0", 1.0, 1.0, 1.0, clean_runs=2), row("b1", 1.0, 1.0, 1.0, clean_runs=1)
    assert not F.judge(t, 0.005)["rule2"]
    t[1] = row("b1", 1.0, 1.0, 1.0, clean_runs=2)
    assert F.judge(t, 0.005)["gain"]
    t[2] = row("b2", 1.0, 1.0, 1.0, old_clean=True, clean_runs=1)
    j = F.judge(t, 0.005)
    assert not j["rule2"] and j["became_unclean"] == ["b2"]


def test_rule3_blocked_by_a_loss_and_needs_both_runs():
    t = base(40)
    t[0] = row("b0", 0.5, 0.65, 0.61)
    assert F.judge(t, 0.005)["rule3"]
    t[0] = row("b0", 0.5, 0.70, 0.55)
    assert not F.judge(t, 0.005)["rule3"]
    t[0], t[1] = row("b0", 0.5, 0.65, 0.61), row("b1", 0.8, 0.7, 0.8)
    j = F.judge(t, 0.005)
    assert not j["rule3"] and j["losses"] == ["b1"]


def test_find_floor_reads_the_real_group():
    found = F.find_floor({"groups": {"real": {"noise_floor": 0.005}, "synthetic": {"noise_floor": 0.006}}})
    assert [f for f in found if "real" in f[0]] == [("groups/real", 0.005)]
