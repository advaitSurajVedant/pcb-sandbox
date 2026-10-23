"""scoreboard/tools/noise_e11.py: the e6 noise arithmetic under the e11 names, on v40's three e11 runs (pcb-gpui)."""
import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import noise_e6  # noqa: E402
import noise_e11  # noqa: E402
from eval import compare  # noqa: E402

RUNS = ["r1", "r2", "r3"]


def make(tmp_path, monkeypatch, table, row_ev="e11", meta_ev="e11", router=None, budget=600):
    """table: board -> 3 cells (T2, clean). The tree is a run folder as eval/jobs/aa_runs.py writes one."""
    monkeypatch.setattr(noise_e11, "ROOT", tmp_path)
    monkeypatch.setattr(noise_e11, "RUN_IDS", RUNS)
    monkeypatch.setattr(noise_e11, "SUITES", {"s": ("s", len(table))})
    records = []
    for k, rid in enumerate(RUNS):
        rd, rows = tmp_path / "runs/eval" / rid / "s", []
        for b, cells in table.items():
            rows.append({"board": b, "seed": 0, "status": "ok", "runtime_s": 500.0, "input_sha256": "h" + b,
                         "tiers": {"evaluator": row_ev, "T0_integrity_ok": True, "T1_shorts": 0, "T3_drc_errors": 0,
                                   "flags": [], "detail": {"capped_types": [], "error_types": {}},
                                   "T2_legal_completion": cells[k][0], "clean_pass": cells[k][1]}})
            (rd / b / "s0").mkdir(parents=True)
            (rd / b / "s0" / "cpu.json").write_text(json.dumps(
                {"status": "done", "cpu_s": 5.0, "wall_s": 4.0, "affinity": "8-15", "started": "2026-01-01T09:00:00",
                 "finished": "2026-01-01T09:00:10", "load_start": [1.5, 1, 1], "load_end": [2.5, 1, 1]}))
        (rd / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        (rd / "summary.json").write_text(json.dumps({"aggregate": compare.aggregate(rows), "meta": {
            "evaluator": meta_ev, "eval_commit": noise_e11.RELEASE_COMMIT + "abc", "suite_sha256": "x", "seeds": [0],
            "budget": {"wall_s_per_board": budget},
            "canary_gate": {"total": 29, "flagged": 29, "false_positives": []}}}))
        records.append(("rec.json", {"id": rid, "suite": "s", "status": "done", "rc": 0,
                                     "router_commit": router or noise_e11.ROUTER_COMMIT, "wall_s": 1.0, "cpu_s": 1.0,
                                     "load_start": [1, 1, 1], "load_end": [1, 1, 1]}))
    core = noise_e11.load_core()
    problems = []
    return core.build("s", records, problems), problems


TABLE = {"A": [(1.0, True), (0.9, True), (0.8, True)], "B": [(0.5, False)] * 3}


def test_floor_is_the_e6_arithmetic_under_the_e11_names(tmp_path, monkeypatch):
    d, problems = make(tmp_path, monkeypatch, TABLE)
    assert problems == []
    g = d["groups"]["real"]
    assert g["se_diff"] == pytest.approx(math.sqrt(2 * 0.01) / 2, abs=1e-6)
    assert g["noise_floor"] == pytest.approx(2.5 * math.sqrt(2 * 0.01) / 2, abs=1e-6)
    assert d["release"] == "e11" and d["task"] == "pcb-gpui" and d["runs"][0]["evaluator"] == "e11"
    assert d["champion"] == "fr-keepout@v40" and d["beside"] == [] and "load_window" not in d
    assert noise_e6.RELEASE == "e6" and noise_e6.RUN_IDS != RUNS and noise_e6.BESIDE  # the e6 module is untouched


@pytest.mark.parametrize("kw", [{"row_ev": "e10"}, {"meta_ev": "e12"}, {"router": "c0ffee00"}])
def test_a_row_or_run_of_another_release_or_router_is_a_problem(tmp_path, monkeypatch, kw):
    _, problems = make(tmp_path, monkeypatch, TABLE, **kw)
    assert problems


def test_report_rewording_fails_when_a_required_sentence_of_the_core_is_gone():
    with pytest.raises(SystemExit):
        noise_e11.reword("| suite | group | boards |\nnothing of the e6 report")
    req = [old.replace("{TASK}", noise_e11.TASK) for old, _, r in noise_e11.REWORD if r]
    text = "\n".join(req) + "\n" + noise_e11.TABLE_HEAD
    out = noise_e11.reword(text)
    assert "300 s" not in out and "600 s per board" in out and "## How the 3 runs are made" in out
    with pytest.raises(SystemExit):
        noise_e11.reword(text + "\n" + req[0])  # a sentence twice
    with pytest.raises(SystemExit):
        noise_e11.reword(text + "\n" + noise_e11.TABLE_HEAD)  # two tables


def test_the_written_report_names_no_e6_budget_or_step():
    text = (ROOT / noise_e11.REPORT).read_text()
    assert "300 s" not in text and "step 3" not in text and "e11-dev-v1" not in text


def test_published_floor_follows_from_the_published_boards():
    d = json.loads((ROOT / "scoreboard/noise/e11-dev-v2-rs2.json").read_text())
    assert d["release"] == "e11" and d["champion"] == "fr-keepout@v40" and d["router_commit"] == "da9944fc"
    assert len(d["boards"]) == 56 and d["n_runs"] == 3 and d["censored"] == []
    assert all(r["evaluator"] == "e11" and r["eval_commit"].startswith("88a24b80") and r["rows"] == 56
               and r["router_commit"] == "da9944fc" for r in d["runs"])
    assert [r["id"] for r in d["runs"]] == noise_e11.RUN_IDS
    assert d["budget"]["wall_s_per_board"] == 600.0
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
    assert {g: s["noise_floor"] for g, s in d["groups"].items()} == {"real": 0.005}
    assert d["groups"]["real"]["run_clean_counts"] == [45, 45, 45] and d["groups"]["real"]["clean_flip_boards"] == []
    assert d["error_rows_and_T0_failures"] == [] and d["stop_before_step_3"] is False


def test_the_clean_count_matches_the_champion_entry():
    ch = json.loads((ROOT / "scoreboard/champions.json").read_text())["suites"]["dev-v2-rs2"]
    assert json.dumps(ch).count("fr-keepout") and "v40" in json.dumps(ch)
    d = json.loads((ROOT / "scoreboard/noise/e11-dev-v2-rs2.json").read_text())
    always = [b for b, v in d["boards"].items() if all(v["clean_by_run"])]
    assert len(always) == 45
