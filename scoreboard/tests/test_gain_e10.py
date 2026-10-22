"""scoreboard/tools/gain_e10.py decide() on made-up rows: +2 clean, +1 large, a lost board, a flip, T0/T1 added,
mean T2 floor, censored rows never clean, wrong run count."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
import gain_e10 as g  # noqa: E402

BOARDS = {"s1": "small", "s2": "small", "s3": "small", "m1": "medium", "m2": "medium", "l1": "large"}
MAN = {"boards": [{"id": b, "band": bd} for b, bd in BOARDS.items()]}


def row(b, clean, t2=1.0, status="ok", t0=True, t1=0):
    return {"board": b, "status": status, "tiers": {"clean_pass": clean, "T0_integrity_ok": t0, "T1_shorts": t1,
            "T2_legal_completion": t2, "T3_drc_errors": 0, "T5_runtime_s": 10.0,
            "detail": {"required_joins": {"all": 5, "made": 5 if clean else 4},
                       "layout": {"version": {"side_by_side": 0.1, "wasted_mm2": 1.0, "via_spots": 2,
                                              "area_per_join_mm2": 2.0}}}}}


def run(clean, **over):
    return [over.get(b) or row(b, b in clean) for b in BOARDS]


BAR = run({"s1", "m1"})


def test_two_more_small_is_yes():
    c = run({"s1", "m1", "s2", "s3"})
    r = g.decide(BAR, [c, c, c], MAN, [])
    assert r["verdict"] == "yes" and r["gained"] == ["s2", "s3"] and not r["lost"]


def test_one_more_large_is_yes():
    c = run({"s1", "m1", "l1"})
    r = g.decide(BAR, [c, c, c], MAN, [])
    assert r["verdict"] == "yes" and r["bands"]["large"]["gained"] == ["l1"]


def test_one_more_small_is_no():
    c = run({"s1", "m1", "s2"})
    r = g.decide(BAR, [c, c, c], MAN, [])
    assert r["verdict"] == "no" and r["failed"] == ["more_clean"]


def test_gain_in_two_runs_only_is_a_flip():
    c, d = run({"s1", "m1", "s2", "s3"}), run({"s1", "m1", "s2"})
    r = g.decide(BAR, [c, c, d], MAN, [])
    assert r["verdict"] == "no" and r["clean"]["cand_every_run"] == 3 and list(r["flips"]) == ["s3"]


def test_lost_in_one_run_is_lost_and_noise_named():
    c, d = run({"s1", "m1", "s2", "s3", "l1"}), run({"m1", "s2", "s3", "l1"})
    e9 = [run({"s1"}), run(set())]
    r = g.decide(BAR, [c, d, c], MAN, e9)
    assert r["verdict"] == "no" and r["failed"] == ["none_lost"]
    assert r["lost"][0]["board"] == "s1" and r["lost"][0]["noise"] is True


def test_t1_added_in_one_run():
    c = run({"s1", "m1", "s2", "s3"})
    d = run({"s1", "m1", "s2", "s3"}, m2=row("m2", False, t1=1))
    r = g.decide(BAR, [c, c, d], MAN, [])
    assert r["verdict"] == "no" and r["added_T0_T1"] == ["m2"]


def test_t0_added_and_t1_none_count():
    d = run({"s1", "m1", "s2", "s3"}, m2=row("m2", False, t0=False), l1=row("l1", False, t1=None))
    r = g.decide(BAR, [d, d, d], MAN, [])
    assert r["added_T0_T1"] == ["l1", "m2"]


def test_mean_t2_floor():
    low = {b: row(b, b in {"s1", "m1", "s2", "s3"}, t2=0.99) for b in BOARDS}
    c = run({"s1", "m1", "s2", "s3"}, **low)
    r = g.decide(BAR, [c, c, c], MAN, [])
    assert r["verdict"] == "no" and r["failed"] == ["mean_T2"] and r["mean_T2"]["change"] == -0.01


def test_censored_row_is_never_clean():
    c = run({"s1", "m1", "s2"}, s3=row("s3", True, status="timeout"))
    r = g.decide(BAR, [c, c, c], MAN, [])
    assert r["clean"]["cand_every_run"] == 3 and r["verdict"] == "no" and r["censored"]["cand"][0] == ["s3"]


def test_two_runs_is_a_problem():
    c = run({"s1", "m1"})
    assert "problems" in g.decide(BAR, [c, c], MAN, [])


def test_missing_board_is_a_problem():
    c = run({"s1", "m1"})[:-1]
    assert "problems" in g.decide(BAR, [c, c, c], MAN, [])
