"""gain_place_v2_e7.py: the guard's reading (program.md: a NEW T0 or T1 failure), the stop checks that can fail, the
version's own floor, and the published verdict of placement-v4 on place-v2 (pcb-jy5i step 4)."""
import hashlib
import importlib.util
import inspect
import json
import math
import statistics
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _load(name):
    spec = importlib.util.spec_from_file_location(f"_{name}_under_test_gv2", ROOT / "scoreboard/tools" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


M = _load("gain_place_v2_e7")
IDS = ["a", "b", "c", "d"]


def row(b, t2=1.0, p0=True, t0=True, t1=0, placed="x"):
    if not p0:
        return {"board": b, "P0_ok": False, "P0_reasons": ["courtyard overlap"],
                "tiers": {"T0_integrity_ok": False, "T1_shorts": None, "T2_legal_completion": 0, "clean_pass": False}}
    return {"board": b, "P0_ok": True, "P0_reasons": [], "sha256": {"placed": placed},
            "tiers": {"T0_integrity_ok": t0, "T1_shorts": t1, "T2_legal_completion": t2, "T3_drc_errors": 0,
                      "clean_pass": bool(t2 == 1.0 and t1 == 0 and t0)}}


def runs(spec):
    """spec = {board: [kwargs per run]} -> [{board: row}, ...] for 3 runs."""
    return [{b: row(b, **spec[b][i]) for b in IDS} for i in range(3)]


def bar_of(grid):
    return {b: {"T2": sum(M.G.t2(g[b]) for g in grid) / 3, "T2_by_run": [M.G.t2(g[b]) for g in grid],
                "clean_by_run": [M.G.clean(g[b]) for g in grid]} for b in IDS}


def case(a_grid_t1=(3, 3, 3), cand=None):
    grid = runs({"a": [{"t2": 0.5, "t1": t} for t in a_grid_t1], "b": [{"t2": 0.5}] * 3, "c": [{}] * 3,
                 "d": [{"p0": False}] * 3})
    spec = {"a": [{"t2": 0.9, "t1": 2}] * 3, "b": [{"t2": 0.9}] * 3, "c": [{}] * 3, "d": [{}] * 3}
    spec.update(cand or {})
    c = runs(spec)
    res = M.G.gain(IDS, bar_of(grid), {b: 0.0 for b in IDS}, c, 0.005)
    return grid, c, res, M.new_failures(IDS, grid, c)


def test_the_gain_definitions_are_the_place_v1_tools_unchanged():
    fresh = _load("gain_place_p1")
    for name in ("gain", "t2", "clean", "fails", "mean"):
        assert inspect.getsource(getattr(M.G, name)) == inspect.getsource(getattr(fresh, name)), name
    assert fresh.SUITE == "place-v1" and fresh.VS != M.VS and M.G.VS == M.VS


def test_a_short_the_bar_has_in_every_run_is_not_new_and_does_not_decide():
    _, _, res, nf = case()
    assert [len(nf[k]) for k in ("P0", "new_T0", "new_T1", "not_new")] == [0, 0, 0, 3]
    assert nf["not_new"][0] == {"run": 1, "board": "a", "tier": "T1", "candidate_T1": 2,
                                "bar_fails_by_run": [True, True, True], "bar_T1_by_run": [3, 3, 3]}
    assert res["line_gain"]["verdict"] == "no" and "guard" in res["line_gain"]["rule"]   # the old tool's guard
    lg = M.decide(res, nf)
    assert lg["verdict"] == "yes" and lg["rule"].startswith("rule 1") and lg["vs"] == M.VS
    assert set(lg) == {"verdict", "rule", "vs"}


def test_a_short_the_bar_lacks_in_one_run_is_new():
    _, _, res, nf = case(a_grid_t1=(3, 3, 0))
    assert len(nf["new_T1"]) == 3 and not nf["not_new"]
    lg = M.decide(res, nf)
    assert lg["verdict"] == "no" and "new T0 or T1" in lg["rule"]


def test_a_short_on_a_board_without_a_grid_placement_is_new():
    _, _, res, nf = case(cand={"d": [{}, {"t1": 1}, {}]})
    assert [(e["run"], e["board"]) for e in nf["new_T1"]] == [(2, "d")]
    assert M.decide(res, nf)["verdict"] == "no"


def test_a_T0_failure_is_new_where_the_bar_passes_T0_and_not_new_where_it_never_does():
    _, _, res, nf = case(cand={"b": [{"t2": 0.9, "t0": False}, {"t2": 0.9}, {"t2": 0.9}]})
    assert [(e["board"], e["tier"]) for e in nf["new_T0"]] == [("b", "T0")]
    assert M.decide(res, nf)["verdict"] == "no"
    _, _, _, nf = case(cand={"d": [{"t0": False}, {}, {}]})   # the grid has no placement of d in any run
    assert not nf["new_T0"] and ("d", "T0") in [(e["board"], e["tier"]) for e in nf["not_new"]]


def test_a_P0_failure_in_any_run_is_no_and_names_the_board_and_the_check():
    _, _, res, nf = case(cand={"b": [{"t2": 0.9}, {"p0": False}, {"t2": 0.9}]})
    assert nf["P0"] == [{"run": 2, "board": "b", "reasons": ["courtyard overlap"]}]
    lg = M.decide(res, nf)
    assert lg["verdict"] == "no" and lg["rule"].startswith("guard: a P0 failure")


def test_without_a_T0_or_T1_row_the_word_is_the_old_tools():
    for cand in (None, {"c": [{"t2": 0.5}] * 3}, {"b": [{"t2": 0.5}] * 3, "d": [{"p0": False}] * 3}):
        spec = {"a": [{"t2": 0.9}] * 3}
        spec.update(cand or {})
        grid, c, res, nf = case(a_grid_t1=(0, 0, 0), cand=spec)
        if not nf["P0"]:
            assert M.decide(res, nf) == res["line_gain"], cand
    _, _, res, nf = case(a_grid_t1=(0, 0, 0), cand={"a": [{"t2": 0.9}] * 3, "c": [{"t2": 0.5}] * 3})
    assert M.decide(res, nf)["verdict"] == "not decided"   # a fall beyond the bound
    _, _, res, nf = case(a_grid_t1=(0, 0, 0), cand={"a": [{"t2": 0.5}] * 3, "b": [{"t2": 0.5}] * 3,
                                                   "d": [{"t2": 0.0}] * 3})
    assert M.decide(res, nf) == {"verdict": "no", "rule": "no gain rule holds", "vs": M.VS}


def test_rows_that_differ_from_the_run_report_are_named():
    rows = {b: row(b, t2=0.9) for b in IDS}
    pub = [{"board": b, "P0": True, "T0": True, "T1": 0, "T2": 0.9, "T3": 0, "clean": False} for b in IDS]
    assert M.report_rows_differ(rows, {"rows": pub}) == []
    assert M.report_rows_differ(rows, {"rows": [dict(pub[0], T2=0.91)] + pub[1:]}) == ["a"]
    assert M.report_rows_differ(rows, {"rows": [dict(pub[0], T1=1)] + pub[1:]}) == ["a"]
    assert M.report_rows_differ(rows, {"rows": pub[1:]}) == ["a"]
    assert M.report_rows_differ(rows, {"rows": pub + [dict(pub[0], board="z")]}) == ["z"]


def test_a_loaded_wave_or_a_wave_outside_both_tree_checks_stops():
    ok = {"same_eval_tree_as_release": False, "tree_rule_ok": True, "loaded": False}
    assert M.waves_problems("r", {"waves": {"1": ok, "2": dict(ok, same_eval_tree_as_release=True, tree_rule_ok=False),
                                            "summary": {}}}) == []
    assert len(M.waves_problems("r", {"waves": {"1": dict(ok, loaded=True)}})) == 1
    assert len(M.waves_problems("r", {"waves": {"1": dict(ok, tree_rule_ok=False)}})) == 1
    assert len(M.waves_problems("r", {"waves": {"summary": {}}})) == 1


def test_the_rules_are_fixed_once_and_an_edited_head_stops(tmp_path, capsys):
    md = tmp_path / (M.STEM + ".md")
    md.parent.mkdir(parents=True)
    (tmp_path / M.RULES_FILE).parent.mkdir(parents=True)
    md.write_text("# t\n\n## RULES\nr1\n\n" + M.G.MARK + ": x -->\nNUMBERS\n")
    head = M.head_of(md.read_text())
    assert head.endswith("x -->\n") and "NUMBERS" not in head
    with pytest.raises(M.Stop):
        M.rules_fixed(head, tmp_path)   # not recorded yet
    assert M.fix_rules(tmp_path) == 0
    assert M.rules_fixed(head, tmp_path)["sha256"] == hashlib.sha256(head.encode()).hexdigest()
    assert M.fix_rules(tmp_path) == 2   # once
    with pytest.raises(M.Stop):
        M.rules_fixed(head.replace("r1", "r2"), tmp_path)
    with pytest.raises(M.Stop):
        M.head_of("no marker")
    capsys.readouterr()


def test_own_floor_and_the_noise_files_keys():
    c = runs({"a": [{"t2": 0.90}, {"t2": 0.92}, {"t2": 0.94}], "b": [{"t2": 0.9}] * 3, "c": [{}] * 3, "d": [{}] * 3})
    tab, gb, f2, ratio = M.own_floor(IDS, c, 0.005)
    se = math.sqrt(2 * statistics.stdev([0.90, 0.92, 0.94]) ** 2) / 4
    assert abs(gb["se_diff"] - se) < 2e-6 and abs(f2 - max(2.5 * se, 0.005)) < 5e-6 and ratio == round(f2 / 0.005, 3)
    assert gb["noisy_boards"] == ["a"]
    noise = {"floors": {"champion_grid": 0.005, "line_best": None, "ratio": None, "for_the_lead": None},
             "line_best": None, "line_best_note": "absent", "boards": {"k": 1}, "rules": ["R1"]}
    new = M.noise_update(noise, tab, gb, f2, ratio, None, [{"id": "r1"}])
    assert list(new) == list(noise) and new["boards"] == noise["boards"] and new["rules"] == noise["rules"]
    assert new["floors"] == {"champion_grid": 0.005, "line_best": f2, "ratio": ratio, "for_the_lead": None}
    assert new["line_best"]["groups"]["real"] == gb and new["line_best"]["generated_by"] == M.ME
    assert noise["line_best"] is None   # the input is not changed
    assert M.noise_update(new, tab, gb, f2, ratio, None, [{"id": "r1"}]) == new   # a second write moves nothing


def _published():
    paths = [ROOT / (M.STEM + ".json"), ROOT / (M.STEM + ".md"), ROOT / M.NOISE]
    if not paths[0].exists():
        pytest.skip("the place-v2 verdict of placement-v4 is not published in this tree")
    return json.loads(paths[0].read_text()), paths[1].read_text(), json.loads(paths[2].read_text())


def test_published_verdict_record():
    rep, md, noise = _published()
    lg = rep["line_gain"]
    assert set(lg) == {"verdict", "rule", "vs"} and lg["verdict"] in ("yes", "no", "not decided") and lg["vs"] == M.VS
    assert f"line_gain: {lg['verdict']}; rule: {lg['rule']}; vs: {lg['vs']}" in md
    head = M.head_of(md)
    assert hashlib.sha256(head.encode()).hexdigest() == rep["rules_fixed"]["sha256"]
    assert rep["rules"] in head and "NEW READING" in rep["rules"]
    assert rep["suite"] == "place-v2" and rep["evaluator"] == "e7" and rep["scorer"] == "p1"
    assert rep["candidate"]["commit"] == "c28ee7c" and len(rep["per_board"]) == 35 and len(rep["per_run"]) == 3
    g = rep["guard"]
    assert g["rows"] == 105
    assert g["holds"] == (not (g["P0_failures"] or g["new_T0_failures"] or g["new_T1_failures"]))
    if lg["verdict"] == "yes":
        assert g["holds"] and rep["rules_that_hold"] and not rep["rule3"]["fall_beyond_bound"]
    for e in g["failures_that_are_not_new"]:   # each rests on the published bar: the grid fails there in 3 of 3 runs
        assert all(e["bar_fails_by_run"])
    if rep["line_gain_under_the_place_v1_tools_guard"]["verdict"] != lg["verdict"]:
        assert any(x.startswith("FOR THE LEAD TO OVERRULE") for x in rep["for_the_lead"])
    for x in rep["for_the_lead"]:
        assert x in md
    # the e7 block (live until pcb-it1r's e9 block of 2026-10-16 moved it under "previous") names no place-v2 champion
    ch = json.loads((ROOT / "scoreboard/champions.json").read_text())
    while ch.get("evaluator") != "e7":
        ch = ch["previous"]
    assert "place-v2" not in json.dumps(ch)


def test_published_numbers_recompute_from_the_reports_own_tables():
    rep, _, noise = _published()
    pb, r1 = rep["per_board"], rep["rule1"]
    assert abs(statistics.fmean(v["candidate_T2"] for v in pb.values()) - r1["candidate_mean_T2"]) < 2e-6
    assert abs(statistics.fmean(v["bar_T2"] for v in pb.values()) - r1["bar_mean_T2"]) < 2e-6
    assert abs(r1["bar_mean_T2"] - rep["bar"]["mean_T2"]) < 2e-6
    assert abs(r1["rise"] - (r1["candidate_mean_T2"] - r1["bar_mean_T2"])) < 2e-6
    assert r1["threshold"] == max(0.005, round(min(0.01, (1 - r1["bar_mean_T2"]) / 4), 6))
    assert r1["holds"] == (r1["rise"] >= r1["threshold"])
    for i, x in enumerate(rep["per_run"]):
        run_rep = json.loads((ROOT / x["run_report"]).read_text())
        assert (x["P0_pass"], x["mean_T2"], x["clean"]) == (run_rep["P0_pass"], run_rep["mean_T2"], run_rep["clean"])
        assert abs(statistics.fmean(v["candidate_T2_by_run"][i] for v in pb.values()) - x["mean_T2"]) < 2e-6
    fl, lb = rep["floors"], noise["line_best"]
    assert noise["floors"]["line_best"] == fl["line_best_placement_v4"] and noise["floors"]["ratio"] == fl["ratio"]
    assert noise["floors"]["champion_grid"] == fl["champion_grid"] == 0.005
    se = math.sqrt(2 * sum(statistics.stdev(d["T2_by_run"]) ** 2 for d in lb["boards"].values())) / 35
    assert abs(se - fl["line_best_se_diff"]) < 2e-6
    assert abs(max(2.5 * se, 0.005) - fl["line_best_placement_v4"]) < 5e-6
    assert [r["id"] for r in lb["runs"]] == M.CAND["runs"] and lb["generated_by"] == M.ME
    assert (fl["for_the_lead"] is None) == (fl["ratio"] <= 2 and not fl["rules_that_differ_under_the_larger_floor"])
    assert rep["noisy_count"] == sum(d["noisy"] for d in lb["boards"].values())
