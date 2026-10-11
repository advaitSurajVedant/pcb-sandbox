"""scoreboard/tools/noise_e7.py: the e6 noise arithmetic under the e7 names, on composed runs (pcb-cead)."""
import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import noise_e6  # noqa: E402
import noise_e7  # noqa: E402
from eval import compare  # noqa: E402

RUNS = ["c1", "c2", "c3"]
WINDOW = [{"run": 1, "from": "2026-01-01T10:00:00", "to": "2026-01-01T10:10:00", "routing": True, "what": "w",
           "source": "s"}]


def make(tmp_path, monkeypatch, table, row_ev="e7", meta_ev="e7"):
    """table: board -> 3 cells (T2, clean). The tree is a run folder as compose_e7.py writes one."""
    monkeypatch.setattr(noise_e7, "ROOT", tmp_path)
    monkeypatch.setattr(noise_e7, "RUN_IDS", RUNS)
    monkeypatch.setattr(noise_e7, "SUITES", {"s": ("s", len(table))})
    records = []
    for k, rid in enumerate(RUNS):
        rd, rows = tmp_path / "runs/eval" / rid / "s", []
        for b, cells in table.items():
            rows.append({"board": b, "seed": 0, "status": "ok", "runtime_s": 10.0, "input_sha256": "h" + b,
                         "tiers": {"evaluator": row_ev, "T0_integrity_ok": True, "T1_shorts": 0, "T3_drc_errors": 0,
                                   "flags": [], "detail": {"capped_types": [], "error_types": {}},
                                   "T2_legal_completion": cells[k][0], "clean_pass": cells[k][1]}})
            (rd / b / "s0").mkdir(parents=True)
            (rd / b / "s0" / "cpu.json").write_text(json.dumps(
                {"status": "done", "cpu_s": 5.0, "wall_s": 4.0, "affinity": "0-7", "started": "2026-01-01T09:00:00",
                 "finished": "2026-01-01T09:00:10", "load_start": [1.5, 1, 1], "load_end": [2.5, 1, 1]}))
        (rd / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        (rd / "summary.json").write_text(json.dumps({"aggregate": compare.aggregate(rows), "meta": {
            "evaluator": meta_ev, "eval_commit": noise_e7.RELEASE_COMMIT + "abc", "suite_sha256": "x", "seeds": [0],
            "budget": {"wall_s_per_board": 300},
            "canary_gate": {"total": 20, "flagged": 20, "false_positives": []}}}))
        records.append(("rec.json", {"id": rid, "suite": "s", "status": "done", "rc": 0,
                                     "router_commit": noise_e7.ROUTER_COMMIT, "wall_s": 1.0, "cpu_s": 1.0,
                                     "load_start": [1, 1, 1], "load_end": [1, 1, 1]}))
    core = noise_e7.load_core()
    core.BESIDE = WINDOW
    problems = []
    return core.build("s", records, problems), problems


TABLE = {"A": [(1.0, True), (0.9, True), (0.8, True)], "B": [(0.5, False)] * 3}


def test_floor_is_the_e6_arithmetic_under_the_e7_names(tmp_path, monkeypatch):
    d, problems = make(tmp_path, monkeypatch, TABLE)
    assert problems == []
    g = d["groups"]["real"]
    assert g["se_diff"] == pytest.approx(math.sqrt(2 * 0.01) / 2, abs=1e-6)
    assert g["noise_floor"] == pytest.approx(2.5 * math.sqrt(2 * 0.01) / 2, abs=1e-6)
    assert d["release"] == "e7" and d["task"] == noise_e7.TASK and d["runs"][0]["evaluator"] == "e7"
    assert d["error_rows_and_T0_failures"] == [] and d["stop_before_step_3"] is False
    assert noise_e6.RELEASE == "e6" and noise_e6.RUN_IDS != RUNS  # the e6 module is not touched


@pytest.mark.parametrize("ev", [{"row_ev": "e6"}, {"meta_ev": "e6"}, {"row_ev": "e6", "meta_ev": "e6"}])
def test_a_row_or_a_run_scored_by_e6_is_a_problem(tmp_path, monkeypatch, ev):
    _, problems = make(tmp_path, monkeypatch, TABLE, **ev)
    assert problems


def test_report_rewording_fails_when_a_sentence_of_the_core_is_gone():
    with pytest.raises(SystemExit):
        noise_e7.reword("| suite | group | boards |\nnothing of the e6 report")
    text = "\n".join(old.replace("{TASK}", noise_e7.TASK) for old, _ in noise_e7.REWORD) + "\n" + noise_e7.TABLE_HEAD
    out = noise_e7.reword(text)
    assert "three A/A runs" not in out and "## How the 3 runs are made" in out and "Checks replaced" in out
    with pytest.raises(SystemExit):
        noise_e7.reword(text + "\n" + noise_e7.TABLE_HEAD)  # two tables: the place of the preface is not known
    assert len(noise_e7.SAYS) == 4 and len(noise_e7.CHECKS_REPLACED) == 5


@pytest.mark.parametrize("label,n,floors", [("dev-v2", 56, {"real": 0.005145}),
                                            ("dev-v1", 97, {"real": 0.005, "synthetic": 0.005})])
def test_published_floors_follow_from_the_published_boards(label, n, floors):
    d = json.loads((ROOT / f"scoreboard/noise/e7-{label}.json").read_text())
    assert d["release"] == "e7" and d["champion"] == "fr-keepout@v21" and d["router_commit"] == "f5d8428"
    assert len(d["boards"]) == n and d["n_runs"] == 3 and d["censored"] == []
    assert all(r["evaluator"] == "e7" and r["eval_commit"].startswith("fdd5eef") and r["rows"] == n
               and r["router_commit"] == "f5d8428" for r in d["runs"])
    assert [r["id"] for r in d["runs"]] == noise_e7.RUN_IDS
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
    assert {g: s["noise_floor"] for g, s in d["groups"].items()} == floors
    assert d["error_rows_and_T0_failures"] == [] and d["stop_before_step_3"] is False
