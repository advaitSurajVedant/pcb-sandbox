"""scoreboard/tools/noise_e6.py: the e6 layer over noise_e5 (evaluator check, error rows, timing, beside windows)
and the published e6 noise files (floors rebuilt from the committed per-board spreads)."""
import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import noise_e5  # noqa: E402
import noise_e6  # noqa: E402
from eval import compare  # noqa: E402

RUNS = ["a1", "a2", "a3"]
WINDOW = [{"run": 1, "from": "2026-01-01T10:00:00", "to": "2026-01-01T10:10:00", "routing": True, "what": "w",
           "source": "s"}]


def make(tmp_path, monkeypatch, table, times=None, tamper=None):
    """table: board -> 3 cells; a cell is (T2, clean), ("T0", T2), ("error", message) or "timeout"."""
    monkeypatch.setattr(noise_e6, "ROOT", tmp_path)
    monkeypatch.setattr(noise_e6, "RUN_IDS", RUNS)
    monkeypatch.setattr(noise_e6, "SUITES", {"s": ("s", len(table))})
    monkeypatch.setattr(noise_e6, "BESIDE", WINDOW)
    records = []
    for k, rid in enumerate(RUNS):
        rd = tmp_path / "runs/eval" / rid / "s"
        rows = []
        for b, cells in table.items():
            cell, status = cells[k], "ok"
            base = {"evaluator": "e6", "T0_integrity_ok": True, "T1_shorts": 0, "T3_drc_errors": 0, "flags": [],
                    "detail": {"capped_types": [], "error_types": {}}}
            if cell == "timeout":
                status, tiers = "timeout", {}
            elif cell[0] == "T0":
                tiers = {**base, "T0_integrity_ok": False, "T2_legal_completion": cell[1], "clean_pass": False}
            elif cell[0] == "error":
                tiers = {"evaluator": "e6", "T0_integrity_ok": True, "T1_shorts": None, "T2_legal_completion": None,
                         "T3_drc_errors": None, "clean_pass": False, "flags": ["error"], "detail": {"error": cell[1]}}
            else:
                tiers = {**base, "T2_legal_completion": cell[0], "clean_pass": cell[1]}
            rows.append({"board": b, "seed": 0, "status": status, "runtime_s": 10.0, "input_sha256": "h" + b,
                         "tiers": tiers})
            start, end = (times or {}).get(b, ("2026-01-01T09:00:00", "2026-01-01T09:00:10"))
            (rd / b / "s0").mkdir(parents=True)
            (rd / b / "s0" / "cpu.json").write_text(json.dumps(
                {"status": "done", "cpu_s": 5.0 + k, "wall_s": 4.0 + k, "affinity": "0-7,16-23", "started": start,
                 "finished": end, "load_start": [1.5, 1, 1], "load_end": [2.5, 1, 1]}))
        agg = compare.aggregate(rows)
        if tamper and k == 0:
            agg = {**agg, **tamper}
        (rd / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        (rd / "summary.json").write_text(json.dumps({"aggregate": agg, "meta": {
            "evaluator": "e6", "eval_commit": noise_e6.RELEASE_COMMIT + "abc", "suite_sha256": "x", "seeds": [0],
            "budget": {"wall_s_per_board": 300},
            "canary_gate": {"total": 20, "flagged": 20, "false_positives": []}}}))
        records.append(("rec.json", {"id": rid, "suite": "s", "status": "done", "rc": 0,
                                     "router_commit": noise_e6.ROUTER_COMMIT, "wall_s": 1.0, "cpu_s": 1.0,
                                     "load_start": [1, 1, 1], "load_end": [1, 1, 1]}))
    problems = []
    return noise_e6.build("s", records, problems), problems


def test_floor_is_the_e5_arithmetic_under_the_e6_names(tmp_path, monkeypatch):
    d, problems = make(tmp_path, monkeypatch, {"A": [(1.0, True), (0.9, True), (0.8, True)],
                                               "B": [(0.5, False)] * 3})
    assert problems == []
    g = d["groups"]["real"]
    assert g["se_diff"] == pytest.approx(math.sqrt(2 * 0.01) / 2, abs=1e-6)
    assert g["noise_floor"] == pytest.approx(2.5 * math.sqrt(2 * 0.01) / 2, abs=1e-6)
    assert d["release"] == "e6" and d["champion"] == noise_e6.CHAMPION and d["task"] == noise_e6.TASK
    assert d["runs"][0]["eval_commit"].startswith(noise_e6.RELEASE_COMMIT) and d["runs"][0]["evaluator"] == "e6"
    assert d["boards"]["A"]["wall_s_by_run"] == [4.0, 5.0, 6.0] and d["boards"]["A"]["cpu_s_by_run"] == [5.0, 6.0, 7.0]
    assert d["boards"]["A"]["load1_start_by_run"] == [1.5] * 3 and d["boards"]["A"]["load1_end_by_run"] == [2.5] * 3
    assert d["error_rows_and_T0_failures"] == [] and d["stop_before_step_3"] is False
    assert noise_e5.RELEASE == "e5" and noise_e5.CHAMPION == "fr-keepout@v16"  # the e5 module is not touched


def test_stored_aggregate_must_match_the_rows(tmp_path, monkeypatch):
    _, problems = make(tmp_path, monkeypatch, {"A": [(1.0, True)] * 3}, tamper={"mean_T2": 0.5})
    assert any("aggregate mean_T2" in p and "a1/s" in p for p in problems) and len(problems) == 1
    _, problems = make(tmp_path / "t", monkeypatch, {"A": [(1.0, True)] * 3}, tamper={"T0_failures": 1})
    assert any("aggregate T0_failures" in p for p in problems)


def test_t0_failure_is_listed_and_stops_step_3(tmp_path, monkeypatch):
    d, problems = make(tmp_path, monkeypatch, {"A": [(1.0, True), ("T0", 0.9), (1.0, True)],
                                               "B": [(1.0, True)] * 3})
    assert problems == []
    assert d["stop_before_step_3"] is True and d["runs"][1]["T0_failures"] == 1
    assert d["error_rows_and_T0_failures"] == [{"run": 2, "id": "a2", "board": "A", "kind": "T0 failure",
                                                "status": "ok", "flags": [], "T0": False, "message": None}]
    assert "STOP before step 3" in noise_e6.report({"s": d})


def test_evaluator_error_row_is_listed_with_its_message_and_blocks_the_files(tmp_path, monkeypatch):
    d, problems = make(tmp_path, monkeypatch, {"A": [(1.0, True), ("error", "did not converge"), (1.0, True)]})
    assert any("A ok without T2" in p for p in problems)
    e = d["error_rows_and_T0_failures"]
    assert len(e) == 1 and e[0]["kind"] == "error row" and e[0]["message"] == "did not converge" and e[0]["run"] == 2
    assert d["stop_before_step_3"] is True


def test_timeout_is_censored_not_an_error_row(tmp_path, monkeypatch):
    d, problems = make(tmp_path, monkeypatch, {"A": [(0.8, False), "timeout", (0.6, False)],
                                               "B": [(1.0, True)] * 3})
    assert problems == []
    assert d["boards"]["A"]["censored_runs"] == [2] and d["censored"] == [{"board": "A", "runs": [2]}]
    assert d["error_rows_and_T0_failures"] == [] and d["stop_before_step_3"] is False


def test_beside_window_compares_the_runs_on_the_boards_that_ran_then(tmp_path, monkeypatch):
    inside = ("2026-01-01T09:59:00", "2026-01-01T10:01:00")
    d, problems = make(tmp_path, monkeypatch,
                       {"A": [(0.5, False), (1.0, True), (1.0, True)],   # run 1 alone differs
                        "B": [(0.9, True), (0.9, True), (0.7, True)],    # run 1 differs from run 3 only
                        "C": [(1.0, True)] * 3,                          # in the window, no difference
                        "D": [(0.2, False), (1.0, True), (1.0, True)]},  # differs, but ran outside the window
                       times={"A": inside, "B": inside, "C": ("2026-01-01T10:09:59", "2026-01-01T10:20:00")})
    assert problems == []
    (w,) = d["beside"]
    assert w["boards_in_window"] == ["A", "B", "C"] and w["boards_outside_window"] == 1
    assert w["boards_where_this_run_differs_from_another"] == ["A", "B"]
    assert [a["board"] for a in w["boards_where_this_run_alone_differs"]] == ["A"]
    assert w["mean_T2_by_run"] == [0.8, pytest.approx(0.966667, abs=1e-6), 0.9]
    assert w["wall_s_by_run"] == [12.0, 15.0, 18.0] and w["cpu_s_by_run"] == [15.0, 18.0, 21.0]
    assert w["noisy_in_window"] == 2 and w["noisy_outside_window"] == 1 and w["clean_by_run"] == [2, 3, 3]
    assert w["boards_where_each_run_alone_differs_count"] == [1, 0, 1]  # A by run 1, B by run 3
    assert d["boards"]["A"]["ran_in_beside_window_of_runs"] == [1] and d["boards"]["D"]["ran_in_beside_window_of_runs"] == []
    assert noise_e6.odd_one_out(d, ["A", "B", "C", "D"], 0) == ["A", "D"]
    text = noise_e6.report({"s": d})
    assert "RUN 1 AGAINST THE OTHER TWO on these 3 boards" in text
    assert "it alone differs (the other two agree) on 1: A (T2 0.5000 / 1.0000 / 1.0000, clean nyy)" in text
    assert "run 1 / 2 / 3 is the one that alone differs: 1 / 0 / 1." in text


@pytest.mark.parametrize("label,n", [("dev-v2", 56), ("dev-v1", 97)])
def test_published_floors_follow_from_the_published_boards(label, n):
    p = ROOT / f"scoreboard/noise/e6-{label}.json"
    if not p.exists():
        pytest.skip("e6 noise file not published")
    d = json.loads(p.read_text())
    assert d["release"] == "e6" and d["champion"] == "fr-keepout@v21" and d["router_commit"] == "f5d8428"
    assert len(d["boards"]) == n and d["n_runs"] == 3 and d["censored"] == []
    assert all(r["evaluator"] == "e6" and r["eval_commit"].startswith("cce1b7c") and r["rows"] == n
               and r["router_commit"] == "f5d8428" for r in d["runs"])
    for g, s in d["groups"].items():
        names = [b for b, v in d["boards"].items() if v["group"] == g]
        var = sum(d["boards"][b]["T2_spread"] ** 2 for b in names)
        assert s["n_boards"] == len(names)
        assert s["se_diff"] == pytest.approx(math.sqrt(2 * var) / len(names), abs=2e-6)
        assert s["noise_floor"] == pytest.approx(max(2.5 * s["se_diff"], 0.005), abs=3e-6)
        for k in range(3):
            mean = sum(d["boards"][b]["T2_by_run"][k] for b in names) / len(names)
            assert s["run_means_T2"][k] == pytest.approx(mean, abs=2e-6)
            assert s["run_clean_counts"][k] == sum(1 for b in names if d["boards"][b]["clean_by_run"][k])
        assert sorted(s["noisy_boards"]) == sorted(b for b in names if d["boards"][b]["noisy"])
    assert d["stop_before_step_3"] is bool(d["error_rows_and_T0_failures"])
