"""Tests for scoreboard/tools/noise_place_v2_e7.py: the rules witness, the checks of rule R4 on made-up runs (each
one can fail), the information of rule R5, and the published place-v2 files against each other (noise file, bar,
report)."""
import copy
import importlib.util
import json
import math
import statistics
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _load(name="noise_place_v2_e7"):
    spec = importlib.util.spec_from_file_location(f"{name}_under_test", ROOT / f"scoreboard/tools/{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M = _load()
VALS = {"a": [0.5, 0.6, 0.7], "b": [1, 1, 1], "c": [0.9, 0.9, 0.9], "d": [0, 0, 0]}


def row(board, t2, fit=True):
    if not fit:  # no grid fit: no board, no router, P0 fails
        return {"board": board, "P0_ok": False, "scorer": "p1", "evaluator": "e7", "placer": {"status": "failed"},
                "router": None, "load": [1.0, 1.0, 1.0], "sha256": {},
                "tiers": {"evaluator": "e7", "T2_legal_completion": 0.0, "clean_pass": False,
                          "T0_integrity_ok": False, "T1_shorts": None, "T3_drc_errors": None}}
    return {"board": board, "P0_ok": True, "scorer": "p1", "evaluator": "e7", "placer": {"status": "ok"},
            "inner_router": dict(M.PIN, eval_commit="x", command=[]), "router": {"status": "ok", "wall_s": 1.0},
            "load": [1.0, 1.0, 1.0], "sha256": {"placed": "x"},
            "tiers": {"evaluator": "e7", "T2_legal_completion": t2, "clean_pass": t2 == 1, "T0_integrity_ok": True,
                      "T1_shorts": 0, "T3_drc_errors": 0}}


def made_up(monkeypatch, nofit=("d",)):
    """3 made-up runs of 4 boards on which every R4 check holds (the module's counts are set to the made-up ones)."""
    grid, reports = [], []
    for k, rid in enumerate(M.GRID_RUNS):
        by = {b: row(b, v[k], fit=b not in nofit) for b, v in VALS.items()}
        mean = round(sum(r["tiers"]["T2_legal_completion"] for r in by.values()) / len(by), 6)
        clean = sum(bool(r["P0_ok"] and r["tiers"]["clean_pass"]) for r in by.values())
        info = {"rows": len(by), "mean_T2": mean, "clean": clean, "P0_fails": len(nofit),
                "P0_fail_boards": [b for b in VALS if b in nofit]}
        grid.append({"id": rid, "ids": list(VALS), "by": by, "info": info,
                     "key": {"suite": "place-v2", "manifest_sha256": M.SUITE_SHA, "inner_router": dict(M.PIN)},
                     "tree_record": {"waves": {str(i): {"same_eval_tree_as_release": True,
                                                        "status_porcelain_eval": ""} for i in range(1, 10)}}})
        reports.append({"run_id": rid, "mean_T2": mean, "clean": clean, "P0_fails": len(nofit), "checks_failed": [],
                        "load": {"loaded_waves": []}})
    monkeypatch.setattr(M, "N_BOARDS", len(VALS))
    monkeypatch.setattr(M, "N_NO_FIT", len(nofit))
    monkeypatch.setattr(M, "EXPECT_MEAN", [g["info"]["mean_T2"] for g in grid])
    monkeypatch.setattr(M, "EXPECT_RUN3", {"clean": grid[2]["info"]["clean"], "P0_fails": len(nofit)})
    return grid, list(VALS), reports, {"eval_diff_against_release": ["eval/RELEASES"], "status_porcelain_eval": ""}


def test_r4_holds_on_consistent_runs(monkeypatch):
    grid, ids, reports, tree = made_up(monkeypatch)
    checks = M.r4(grid, ids, reports, tree, M.SUITE_SHA)
    assert len(checks) == 11 and all(checks.values()), [k for k, v in checks.items() if not v]
    assert M.r4(grid, ids, reports, dict(tree, eval_diff_against_release=[]), M.SUITE_SHA)[
        "tree_eval_equals_9bf28c5_but_for_RELEASES"]


def _break(name):
    def drop_row(g, r, t):
        del g[1]["by"]["a"]

    def other_evaluator(g, r, t):
        g[0]["by"]["b"]["evaluator"] = "e6"
        g[0]["by"]["b"]["tiers"]["evaluator"] = "e6"

    def other_seed(g, r, t):
        g[2]["by"]["c"]["inner_router"]["seed"] = 1

    def other_mean(g, r, t):
        r[1]["mean_T2"] += 0.000001

    def loaded_wave(g, r, t):
        r[0]["load"]["loaded_waves"] = ["4"]

    def run3_clean(g, r, t):
        g[2]["info"]["clean"] += 1
        r[2]["clean"] += 1

    def other_no_fit(g, r, t):
        g[1]["by"]["c"]["placer"]["status"] = "failed"

    def p0_fail_with_t2(g, r, t):
        g[0]["by"]["d"]["tiers"]["T2_legal_completion"] = 0.3

    def eval_edit(g, r, t):
        t["eval_diff_against_release"] = ["eval/RELEASES", "eval/metrics.py"]

    def eight_waves(g, r, t):
        del g[0]["tree_record"]["waves"]["9"]

    def other_suite(g, r, t):
        g[2]["key"]["manifest_sha256"] = "0" * 64
    return {"rows_35_per_run_ids_one_for_one_with_the_suite": drop_row,
            "suite_file_sha256_is_the_released_one_in_each_run": other_suite,
            "every_row_evaluator_e7_scorer_p1": other_evaluator,
            "pin_fr_keepout_v21_f5d8428_300_s_seed_0": other_seed,
            "each_run_mean_T2_is_the_bead_number_and_its_report": other_mean,
            "run_reports_same_run_no_failed_check_no_LOADED_wave": loaded_wave,
            "run_3_clean_2_P0_fails_10": run3_clean,
            "no_fit_boards_10_and_the_same_in_the_3_runs": other_no_fit,
            "a_P0_fail_row_has_T2_0_and_fails_T0": p0_fail_with_t2,
            "tree_eval_equals_9bf28c5_but_for_RELEASES": eval_edit,
            "each_run_tree_record_9_waves_eval_as_released": eight_waves}[name]


@pytest.mark.parametrize("name", [
    "rows_35_per_run_ids_one_for_one_with_the_suite", "suite_file_sha256_is_the_released_one_in_each_run",
    "every_row_evaluator_e7_scorer_p1", "pin_fr_keepout_v21_f5d8428_300_s_seed_0",
    "each_run_mean_T2_is_the_bead_number_and_its_report", "run_reports_same_run_no_failed_check_no_LOADED_wave",
    "run_3_clean_2_P0_fails_10", "no_fit_boards_10_and_the_same_in_the_3_runs",
    "a_P0_fail_row_has_T2_0_and_fails_T0", "tree_eval_equals_9bf28c5_but_for_RELEASES",
    "each_run_tree_record_9_waves_eval_as_released"])
def test_each_r4_check_can_fail(monkeypatch, name):
    grid, ids, reports, tree = copy.deepcopy(made_up(monkeypatch))
    _break(name)(grid, reports, tree)
    assert M.r4(grid, ids, reports, tree, M.SUITE_SHA)[name] is False


def test_r4_fails_on_an_uncommitted_eval_file_and_on_another_suite_file(monkeypatch):
    grid, ids, reports, tree = made_up(monkeypatch)
    dirty = dict(tree, status_porcelain_eval="?? eval/new.py")
    assert not M.r4(grid, ids, reports, dirty, M.SUITE_SHA)["tree_eval_equals_9bf28c5_but_for_RELEASES"]
    assert not M.r4(grid, ids, reports, tree, "0" * 64)["suite_file_sha256_is_the_released_one_in_each_run"]


def test_pin_is_read_on_the_key_and_on_every_routed_row():
    ok, nofit = row("a", 1), row("d", 0, fit=False)
    key = {"inner_router": dict(M.PIN)}
    assert M.pin_problems("r", key, [ok, nofit]) == []  # a row with no router and no pin record is not a routed row
    for k, v in (("name", "fr-keepout v22"), ("commit", "5a50705"), ("budget_s", 600.0), ("seed", 1)):
        bad = copy.deepcopy(ok)
        bad["inner_router"][k] = v
        assert M.pin_problems("r", key, [bad]) == [f"r: a differs from the pin in ['{k}']"]
        assert len(M.pin_problems("r", {"inner_router": dict(M.PIN, **{k: v})}, [ok])) == 1
    bare = copy.deepcopy(ok)
    del bare["inner_router"]
    assert len(M.pin_problems("r", key, [bare])) == 1
    assert M.pin_differs(dict(M.PIN, commit="f5d8428aa0")) == []


def test_no_fit_reads_the_placer_status_in_suite_order():
    run = {"ids": ["d", "a", "b"], "by": {"a": row("a", 1), "b": row("b", 0, fit=False), "d": row("d", 0, fit=False)}}
    assert M.no_fit(run) == ["d", "b"]


def test_placed_only_se_is_the_same_spread_over_fewer_boards():
    runs = [{b: row(b, v[k], fit=b != "d") for b, v in VALS.items()} for k in range(3)]
    ids = list(VALS)
    tab = M.P.table(runs, ids)
    full, po = M.E5.group_stats(tab, ids, 3), M.placed_only(tab, ids, ["d"])
    se = math.sqrt(2 * statistics.stdev([0.5, 0.6, 0.7]) ** 2)
    assert full["se_diff"] == round(se / 4, 6) and po["se_diff"] == round(se / 3, 6) and po["n_boards"] == 3
    assert "noise_floor" not in po and "information only" in po["label"]
    assert full["noise_floor"] == round(2.5 * se / 4, 6) and tab["d"]["T2_spread"] == 0.0 and not tab["d"]["noisy"]


def test_rules_are_fixed_once_and_a_changed_text_stops_the_build(tmp_path, monkeypatch, capsys):
    problems = []
    M.rules_fixed(problems, tmp_path)
    assert len(problems) == 1 and "absent" in problems[0]
    assert M.fix_rules(tmp_path) == 0
    first = (tmp_path / M.RULES_FILE).read_text()
    assert json.loads(first)["sha256"] == M.rules_sha()
    problems = []
    assert M.rules_fixed(problems, tmp_path)["sha256"] == M.rules_sha() and problems == []
    monkeypatch.setattr(M, "RULES", M.RULES + ["f. a rule added after the read"])
    assert M.fix_rules(tmp_path) == 1 and (tmp_path / M.RULES_FILE).read_text() == first  # never overwritten
    M.rules_fixed(problems, tmp_path)
    assert len(problems) == 1 and "differs" in problems[0]
    capsys.readouterr()


def test_the_place_v1_tool_keeps_its_own_names():
    assert M.P.SUITE == "place-v2" and M.P.GRID_RUNS == M.GRID_RUNS and M.P.BEST_RUNS == []
    fresh = _load("noise_place_p1")
    assert fresh.SUITE == "place-v1" and fresh.EVALUATOR == "e6" and len(fresh.BEST_RUNS) == 3


def _published():
    paths = [ROOT / M.NOISE, ROOT / M.BAR, ROOT / (M.REPORT + ".json"), ROOT / (M.REPORT + ".md")]
    if not all(p.exists() for p in paths):
        pytest.skip("place-v2 noise files are not published in this tree")
    return [json.loads(p.read_text()) for p in paths[:3]] + [paths[3].read_text()]


def _se(boards, n):
    return math.sqrt(2 * sum(statistics.stdev(d["T2_by_run"]) ** 2 for d in boards.values())) / n


def test_published_noise_file_recomputes():
    noise, _, _, _ = _published()
    boards, g = noise["boards"], noise["groups"]["real"]
    assert noise["suite"] == "place-v2" and noise["evaluator"] == "e7" and noise["scorer"] == "p1"
    assert noise["n_runs"] == 3 and len(boards) == 35 and noise["suite_sha256"] == M.SUITE_SHA
    for b, d in boards.items():
        assert abs(statistics.stdev(d["T2_by_run"]) - d["T2_spread"]) < 2e-6, b
        assert d["noisy"] == (d["T2_spread"] > 0 or len(set(d["clean_by_run"])) > 1), b
    assert abs(_se(boards, 35) - g["se_diff"]) < 2e-6
    assert abs(max(2.5 * _se(boards, 35), 0.005) - g["noise_floor"]) < 5e-6
    assert noise["floors"]["champion_grid"] == g["noise_floor"]
    if noise["floors"]["line_best"] is None:   # before a version's verdict on place-v2
        assert noise["line_best"] is None and "absent" in noise["line_best_note"]
    else:   # since pcb-jy5i step 4 these keys are gain_place_v2_e7.py's (tests in test_gain_place_v2_e7.py)
        assert noise["line_best"]["generated_by"] == "scoreboard/tools/gain_place_v2_e7.py"
        assert "gain_place_v2_e7.py" in noise["line_best_note"]
    assert sorted(g["noisy_boards"]) == sorted(b for b, d in boards.items() if d["noisy"])
    assert [r["id"] for r in noise["runs"]] == M.GRID_RUNS
    assert [r["mean_T2"] for r in noise["runs"]] == g["run_means_T2"] == [0.598157, 0.597604, 0.599623]
    for r in noise["runs"]:
        assert r["rows"] == 35 and r["summary_equals_stored"] and not r["censored"] and not r["scorer_errors"]
        assert r["id"] not in M.SET_ASIDE and len(r["no_fit_boards"]) == 10 == r["P0_fails"]
    assert len(noise["checks_r4"]) == 11 and all(noise["checks_r4"].values())
    assert [a["run_id"] for a in noise["set_aside_runs"]] == M.SET_ASIDE


def test_published_no_fit_boards_are_rows_with_t2_0_and_the_placed_se_is_information():
    noise, bar, rep, _ = _published()
    nofit = rep["bar"]["no_fit_boards"]
    assert len(nofit) == 10 and nofit == bar["P0_fail_in_every_run"] and bar["P0_differs_between_runs"] == []
    for b in nofit:
        d = noise["boards"][b]
        assert d["T2_by_run"] == [0.0, 0.0, 0.0] and d["P0_by_run"] == [False, False, False] and not d["noisy"]
    placed = {b: d for b, d in noise["boards"].items() if b not in nofit}
    po = noise["placed_boards_only"]
    assert po["n_boards"] == 25 == len(placed) and abs(_se(placed, 25) - po["se_diff"]) < 2e-6
    assert "noise_floor" not in po and rep["floor"]["placed_boards_only"] == po
    assert rep["floor"]["made_of"] == noise["floor_made_of"] == M.MADE_OF.format(k=10, n=35)


def test_published_bar_is_the_mean_of_the_grid_runs():
    noise, bar, rep, _ = _published()
    assert list(bar["boards"]) == list(noise["boards"]) and bar["n"] == 35
    for b, d in bar["boards"].items():
        assert d["T2_by_run"] == noise["boards"][b]["T2_by_run"]
        assert abs(d["T2"] - statistics.fmean(d["T2_by_run"])) < 2e-6, b
    assert abs(bar["mean_T2"] - statistics.fmean(d["T2"] for d in bar["boards"].values())) < 2e-6
    assert bar["noise_floor"] == noise["floors"]["champion_grid"] == rep["floor"]["champion_grid"]["noise_floor"]
    assert [r["id"] for r in bar["runs"]] == M.GRID_RUNS
    assert bar["clean_by_run"] == [sum(d["clean_by_run"][k] for d in bar["boards"].values()) for k in range(3)]
    assert bar["clean_by_run"][2] == 2 and rep["bar"]["mean_T2"] == bar["mean_T2"]


def test_published_report_is_a_measurement_and_touches_no_champion():
    noise, _, rep, md = _published()
    assert md.splitlines()[0] == M.FIRST == rep["first_line"] and md == M.markdown(rep)
    assert "line_gain" not in rep and "hidden_test" not in rep and "no promotion" in rep["kind"]
    assert rep["rules"] == M.RULES == noise["rules"] and rep["rules_fixed"]["sha256"] == M.rules_sha()
    # the e7 block (live until pcb-it1r's e9 block of 2026-10-16 moved it under "previous") names no place-v2 champion
    ch = json.loads((ROOT / "scoreboard/champions.json").read_text())
    while ch.get("evaluator") != "e7":
        ch = ch["previous"]
    assert "place-v2" not in json.dumps(ch)
    assert rep["champions_and_evaluated"] == M.UNTOUCHED
    assert sorted(rep["load"]["by_run"]) == sorted(M.GRID_RUNS)
    for m in rep["load"]["by_run"].values():
        assert m["loaded_waves_in_the_run_report"] == [] and len(m["load1_before_each_wave"]) == 9
        assert m["marked_waves"] == [int(w) for w, v in m["load1_before_each_wave"].items() if v > 6]
