"""Tests for scoreboard/tools/noise_place_p1.py: the floor arithmetic on made-up rows, the DRC item reading, and the
published place-v1 files against each other (noise file, bar, report)."""
import importlib.util
import json
import math
import statistics
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _load():
    spec = importlib.util.spec_from_file_location("noise_place_p1", ROOT / "scoreboard/tools/noise_place_p1.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M = _load()


def row(board, t2, p0=True, clean=None, t1=0, t3=0):
    return {"board": board, "P0_ok": p0, "scorer": "p1", "evaluator": "e6",
            "tiers": {"T2_legal_completion": t2, "clean_pass": (t2 == 1) if clean is None else clean,
                      "T0_integrity_ok": p0, "T1_shorts": t1, "T3_drc_errors": t3},
            "router": {"status": "ok", "wall_s": 1.0}, "load": [1.0, 1.0, 1.0], "sha256": {"placed": "x"}}


def runs_of(values):
    """values = {board: [t2 run 1, run 2, run 3]} -> 3 runs of {board: row}."""
    return [{b: row(b, v[k]) for b, v in values.items()} for k in range(3)]


def test_floor_is_2_5_se_of_a_difference_of_two_means():
    vals = {"a": [0.5, 0.6, 0.7], "b": [1, 1, 1], "c": [0.9, 0.9, 0.9], "d": [1, 1, 1]}
    ids = list(vals)
    tab = M.table(runs_of(vals), ids)
    g = M.E5.group_stats(tab, ids, 3)
    se = math.sqrt(2 * statistics.stdev([0.5, 0.6, 0.7]) ** 2) / 4
    assert g["se_diff"] == round(se, 6)
    assert g["noise_floor"] == round(2.5 * se, 6)
    assert g["noisy_boards"] == ["a"]
    assert g["run_means_T2"] == [0.85, 0.875, 0.9]
    assert tab["a"]["T2_spread"] == 0.1 and tab["b"]["T2_spread"] == 0.0 and not tab["c"]["noisy"]


def test_floor_never_goes_below_half_a_percent():
    vals = {"a": [0.9, 0.9, 0.9], "b": [1, 1, 1]}
    g = M.E5.group_stats(M.table(runs_of(vals), list(vals)), list(vals), 3)
    assert g["se_diff"] == 0.0 and g["noise_floor"] == 0.005 and g["noisy_boards"] == []


def test_p0_failure_counts_as_t2_0_and_not_clean():
    runs = [{"a": row("a", 0, p0=False, clean=False), "b": row("b", 1)} for _ in range(3)]
    runs[0]["b"] = row("b", 1, p0=False)  # complete and clean by the router, but the placement is not legal
    tab = M.table(runs, ["a", "b"])
    assert tab["a"]["T2_by_run"] == [0.0, 0.0, 0.0] and tab["a"]["clean_by_run"] == [False, False, False]
    assert tab["b"]["clean_by_run"] == [False, True, True] and tab["b"]["clean_flips"] and tab["b"]["noisy"]
    assert M.differs(tab["b"]) and not M.differs(tab["a"])


def test_strip_removes_the_work_keys():
    tab = M.strip(M.table(runs_of({"a": [1, 1, 1]}), ["a"]))
    assert not any(k.startswith("_") for k in tab["a"])


def test_item_kind_reads_the_head_of_the_description_not_the_net_name():
    assert M.item_kind("Track [Net-(U1-Pad3)] on F.Cu, length 1.2 mm") == "track"
    assert M.item_kind("PTH pad 1 [GND] of J1") == "pad"
    assert M.item_kind("Pad 3 [Net-(D1-A)] of U2 on F.Cu") == "pad"
    assert M.item_kind("Via [GND] on F.Cu - B.Cu") == "via"
    assert M.item_kind("Zone [GND] on B.Cu") == "zone"


def test_short_items_keeps_short_types_only():
    drc = {"violations": [
        {"type": "shorting_items", "items": [{"description": "Track [A] on F.Cu", "uuid": "u2"},
                                             {"description": "Pad 1 [B] of R1 on F.Cu", "uuid": "u1"}]},
        {"type": "clearance", "items": [{"description": "Pad 1 [B] of R1 on F.Cu", "uuid": "u1"}]}]}
    s = M.short_items(drc)
    assert len(s) == 1 and s[0]["kind"] == "pad to track" and s[0]["uuids"] == ["u1", "u2"]


def test_drc_side_says_when_the_file_is_absent(tmp_path):
    assert M.drc_side(tmp_path / "none.json") == {"present": False}
    p = tmp_path / "d.json"
    p.write_text(json.dumps({"violations": [{"type": "clearance", "items": []}], "unconnected_items": [{}, {}]}))
    d = M.drc_side(p)
    assert d["present"] and d["short_items"] == [] and d["copper_types"] == {"clearance": 1}
    assert d["unconnected_items"] == 2


def _published():
    paths = [ROOT / M.NOISE, ROOT / M.BAR, ROOT / (M.REPORT + ".json")]
    if not all(p.exists() for p in paths):
        pytest.skip("place-v1 noise files are not published in this tree")
    return [json.loads(p.read_text()) for p in paths]


def _check_side(boards, group):
    n = len(boards)
    var = 0.0
    for b, d in boards.items():
        sd = statistics.stdev(d["T2_by_run"])
        assert abs(sd - d["T2_spread"]) < 2e-6, b
        assert d["noisy"] == (d["T2_spread"] > 0 or len(set(d["clean_by_run"])) > 1), b
        assert abs(statistics.fmean(d["T2_by_run"]) - d["T2_mean"]) < 2e-6, b
        var += sd ** 2
    se = math.sqrt(2 * var) / n
    assert abs(se - group["se_diff"]) < 2e-6
    assert abs(max(2.5 * se, 0.005) - group["noise_floor"]) < 5e-6
    for k in range(3):
        assert abs(statistics.fmean(d["T2_by_run"][k] for d in boards.values()) - group["run_means_T2"][k]) < 2e-6
    assert sorted(group["noisy_boards"]) == sorted(b for b, d in boards.items() if d["noisy"])


def test_published_noise_file_recomputes():
    noise, _, _ = _published()
    assert noise["scorer"] == "p1" and noise["suite"] == "place-v1" and noise["n_runs"] == 3
    assert len(noise["boards"]) == 34 and len(noise["line_best"]["boards"]) == 34
    _check_side(noise["boards"], noise["groups"]["real"])
    _check_side(noise["line_best"]["boards"], noise["line_best"]["groups"]["real"])
    assert "NOT the champion" in noise["line_best"]["label"]
    f = noise["floors"]
    assert f["champion_grid"] == noise["groups"]["real"]["noise_floor"]
    assert (f["for_the_lead"] is not None) == (f["ratio"] > 2)
    for r in noise["runs"] + noise["line_best"]["runs"]:
        assert r["rows"] == 34 and r["summary_equals_stored"] and not r["censored"] and not r["scorer_errors"]


def test_published_bar_is_the_mean_of_the_grid_runs():
    noise, bar, rep = _published()
    assert sorted(bar["boards"]) == sorted(noise["boards"])
    for b, d in bar["boards"].items():
        assert d["T2_by_run"] == noise["boards"][b]["T2_by_run"]
        assert abs(d["T2"] - statistics.fmean(d["T2_by_run"])) < 2e-6, b
    assert abs(bar["mean_T2"] - statistics.fmean(d["T2"] for d in bar["boards"].values())) < 2e-6
    assert bar["noise_floor"] == noise["floors"]["champion_grid"] == rep["floor"]["champion_grid"]["noise_floor"]
    assert [r["id"] for r in bar["runs"]] == M.GRID_RUNS
    assert rep["side_by_side"]["verdict"] is None and "line_gain" not in rep
