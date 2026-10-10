"""scoreboard/tools/noise_e5.py: per-board spread, censoring, clean flips, SE and floor of the A/A noise file."""
import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import noise_e5  # noqa: E402

RUNS = ["a1", "a2", "a3"]


def make(tmp_path, monkeypatch, table, evaluator="e5", gate_flagged=20):
    """table: board -> list of 3 cells; a cell is (T2, clean) or a status string ("timeout", "error", "started")."""
    monkeypatch.setattr(noise_e5, "ROOT", tmp_path)
    monkeypatch.setattr(noise_e5, "RUN_IDS", RUNS)
    monkeypatch.setattr(noise_e5, "SUITES", {"s": ("s", len(table))})
    records = []
    for k, rid in enumerate(RUNS):
        rd = tmp_path / "runs/eval" / rid / "s"
        rows = []
        for b, cells in table.items():
            cell = cells[k]
            status, tiers, cpu_status = "ok", {}, "done"
            if cell == "started":
                cpu_status, tiers = "started", {"evaluator": evaluator, "T2_legal_completion": 0.3, "clean_pass": False}
            elif isinstance(cell, str):
                status = cell
            else:
                tiers = {"evaluator": evaluator, "T0_integrity_ok": True, "T1_shorts": 0,
                         "T2_legal_completion": cell[0], "T3_drc_errors": 0, "clean_pass": cell[1],
                         "detail": {"capped_types": [], "error_types": {}}}
            rows.append({"board": b, "seed": 0, "status": status, "runtime_s": 10.0, "input_sha256": "h" + b,
                         "tiers": tiers})
            (rd / b / "s0").mkdir(parents=True)
            (rd / b / "s0" / "cpu.json").write_text(json.dumps(
                {"status": cpu_status, "cpu_s": 5.0, "affinity": "0-7,16-23"}))
        (rd / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        (rd / "summary.json").write_text(json.dumps({"meta": {
            "evaluator": evaluator, "eval_commit": noise_e5.RELEASE_COMMIT + "abc", "suite_sha256": "x",
            "seeds": [0], "budget": {"wall_s_per_board": 300},
            "canary_gate": {"total": 20, "flagged": gate_flagged, "false_positives": []}}}))
        records.append(("rec.json", {"id": rid, "suite": "s", "status": "done", "rc": 0,
                                     "router_commit": noise_e5.ROUTER_COMMIT, "wall_s": 1.0, "cpu_s": 1.0,
                                     "load_start": [1, 1, 1], "load_end": [1, 1, 1]}))
    problems = []
    return noise_e5.build("s", records, problems), problems


def test_spread_se_and_floor(tmp_path, monkeypatch):
    d, problems = make(tmp_path, monkeypatch, {"A": [(1.0, True), (0.9, True), (0.8, True)],
                                               "B": [(0.5, False)] * 3})
    assert problems == []
    g = d["groups"]["real"]
    assert d["boards"]["A"]["T2_spread"] == pytest.approx(0.1)
    assert d["boards"]["B"]["T2_spread"] == 0 and not d["boards"]["B"]["noisy"]
    assert g["noisy_boards"] == ["A"] and g["clean_flip_boards"] == []
    assert g["se_diff"] == pytest.approx(math.sqrt(2 * 0.01) / 2, abs=1e-6)
    assert g["se_diff_run_means"] == pytest.approx(math.sqrt(2) * 0.05, abs=1e-6)
    assert g["noise_floor"] == pytest.approx(2.5 * math.sqrt(2 * 0.01) / 2, abs=1e-6)
    assert g["run_means_T2"] == [0.75, 0.7, 0.65] and g["run_clean_counts"] == [1, 1, 1]
    assert g["informational_se_one_run_vs_mean_of_runs"] == pytest.approx(math.sqrt(4 / 3 * 0.01) / 2, abs=1e-6)


def test_clean_flip_is_noisy_and_floor_has_a_minimum(tmp_path, monkeypatch):
    d, problems = make(tmp_path, monkeypatch, {"A": [(1.0, True), (1.0, False), (1.0, True)],
                                               "synth-1": [(1.0, True)] * 3})
    assert problems == []
    assert d["boards"]["A"]["noisy"] and d["boards"]["A"]["clean_flips"]
    assert d["groups"]["real"]["se_diff"] == 0 and d["groups"]["real"]["noise_floor"] == 0.005
    assert d["groups"]["synthetic"]["n_boards"] == 1 and d["groups"]["synthetic"]["noisy_boards"] == []


def test_censored_runs_are_listed_and_not_scored(tmp_path, monkeypatch):
    d, problems = make(tmp_path, monkeypatch, {"A": [(0.8, False), "timeout", (0.6, False)],
                                               "B": [(1.0, True), (1.0, True), "started"],
                                               "C": [(0.5, False)] * 3})
    assert problems == []
    a, b = d["boards"]["A"], d["boards"]["B"]
    assert a["T2_by_run"] == [0.8, None, 0.6] and a["censored_runs"] == [2]
    assert a["T2_spread"] == pytest.approx(math.sqrt(0.02), abs=1e-6)
    assert b["T2_by_run"] == [1.0, 1.0, None] and b["censored_runs"] == [3] and not b["noisy"]
    assert d["censored"] == [{"board": "A", "runs": [2]}, {"board": "B", "runs": [3]}]
    g = d["groups"]["real"]
    assert g["censored_boards"] == ["A", "B"] and g["run_means_over_boards"] == 1
    assert g["se_diff"] == pytest.approx(math.sqrt(2 * 0.02) / 3, abs=1e-6)


def test_error_row_scores_zero(tmp_path, monkeypatch):
    d, problems = make(tmp_path, monkeypatch, {"A": [(1.0, True), "error", (1.0, True)]})
    assert problems == []
    a = d["boards"]["A"]
    assert a["T2_by_run"] == [1.0, 0.0, 1.0] and a["clean_flips"] and a["errors"] == [{"run": 2, "status": "error"}]
    assert d["runs"][1]["errors"] == ["A"] and d["runs"][1]["censored"] == []


def test_wrong_evaluator_or_failed_gate_is_a_problem(tmp_path, monkeypatch):
    _, problems = make(tmp_path, monkeypatch, {"A": [(1.0, True)] * 3}, evaluator="e4")
    assert any("evaluator e4" in p for p in problems)
    _, problems = make(tmp_path / "g", monkeypatch, {"A": [(1.0, True)] * 3}, gate_flagged=19)
    assert any("canary gate" in p for p in problems)
