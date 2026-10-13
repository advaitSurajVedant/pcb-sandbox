"""gain_place_suite_e7.py: the regression on placement-v4's published place-v2 verdict and made-up rows (pcb-9hh6).

The regression reads the grid's and placement-v4's published place-v2 rows from the real tree and writes under
tmp_path (--out). Every other test builds a made-up tree of 8 boards under tmp_path (--root) in the real row shapes.
No test opens a joint-search-v2 row.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("gain_place_suite_e7_under_test",
                                               ROOT / "scoreboard/tools/gain_place_suite_e7.py")
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
G = T.G

PIN = "f5d8428"
IDS = [f"toy_{i}" for i in range(8)]
STEM = "scoreboard/reports/toy-report"
PUBLISHED = "scoreboard/reports/2026-10-12-placement-v4-vs-grid-place-v2-e7.json"


def row(b, t2, clean=None, p0=True, t0=True, t1=0):
    if clean is None:
        clean = bool(p0 and t0 and t1 == 0 and t2 >= 1.0)
    return {"board": b, "P0_ok": p0, "P0_reasons": [] if p0 else ["courtyard overlap of a free part"], "scorer": "p1",
            "evaluator": "e7", "inner_router": {"commit": PIN},
            "tiers": {"T0_integrity_ok": t0, "T1_shorts": t1, "T2_legal_completion": t2,
                      "T3_drc_errors": 0 if clean else 1, "clean_pass": clean,
                      "detail": {"unconnected_legal": 0 if t2 >= 1.0 else 1, "required": 10}},
            "sha256": {"placed": f"{b}-placed"}}


def flat(t2, **over):
    s = {b: [t2] * 3 for b in IDS}
    s.update(over)
    return s


def runs_from(spec, n=3):
    return [[row(b, **(spec[b][i] if isinstance(spec[b][i], dict) else {"t2": spec[b][i]})) for b in IDS]
            for i in range(n)]


def put_run(root, run, rows, commit, ssha):
    d = root / "runs/eval" / run / "toy"
    d.mkdir(parents=True)
    (d / "rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (d / "meta.json").write_text(json.dumps({"key": {"scorer": "p1", "inner_router": {"commit": PIN},
                                                     "manifest_sha256": ssha, "source": "placer", "commit": commit}}))
    (d / "tree_record.json").write_text(json.dumps({"waves": {"1": {
        "loaded": False, "same_eval_tree_as_release": True, "tree_commit": "feedbeef00"}}}))
    rp = {"run_id": run, "complete_run_for_the_verdict": True, "checks_failed": [],
          "rows": [{"board": r["board"], "P0": r["P0_ok"], "T0": r["tiers"]["T0_integrity_ok"],
                    "T1": r["tiers"]["T1_shorts"], "T2": r["tiers"]["T2_legal_completion"],
                    "T3": r["tiers"]["T3_drc_errors"], "clean": G.clean(r)} for r in rows],
          "P0_pass": sum(bool(r["P0_ok"]) for r in rows), "mean_T2": G.r6(G.mean(G.t2(r) for r in rows)),
          "clean": sum(G.clean(r) for r in rows),
          "load": {"rule": "made-up", "pre_load1_range": [0, 1], "post_load1_range": [0, 1], "loaded_waves": [],
                   "holds": 0, "samples": []}}
    p = root / f"scoreboard/reports/{run}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(rp))
    return hashlib.sha256((d / "rows.jsonl").read_bytes()).hexdigest()


def make(root, side, cand, mode="verdict", n_cand=3, mutate=None):
    """A made-up tree: the suite, 3 runs of the side (also published as the bar), n_cand runs of the candidate."""
    root.mkdir(parents=True, exist_ok=True)
    (root / "eval/suites").mkdir(parents=True)
    raw = json.dumps({"ids": IDS}).encode()
    (root / "eval/suites/toy.json").write_bytes(raw)
    ssha = hashlib.sha256(raw).hexdigest()
    s_runs, c_runs = runs_from(side), runs_from(cand, n_cand)
    if mutate:
        mutate(s_runs, c_runs)
    side_ids, cand_ids = [f"side-r{i + 1}" for i in range(3)], [f"cand-r{i + 1}" for i in range(n_cand)]
    shas = [put_run(root, rid, rows, "51de000", ssha) for rid, rows in zip(side_ids, s_runs)]
    for rid, rows in zip(cand_ids, c_runs):
        put_run(root, rid, rows, "abc1234", ssha)
    boards = {}
    for j, b in enumerate(IDS):
        t = [G.t2(r[j]) for r in s_runs]
        boards[b] = {"T2": G.r6(G.mean(t)), "T2_by_run": [G.r6(x) for x in t],
                     "clean_by_run": [G.clean(r[j]) for r in s_runs]}
    bar = {"suite_sha256": ssha, "release": "e7", "evaluator": "e7", "scorer": "p1", "P0_differs_between_runs": False,
           "P0_fail_in_every_run": [], "noise_floor": 0.005, "suite_release_commit": "made-up",
           "mean_T2": G.r6(G.mean(v["T2"] for v in boards.values())),
           "runs": [{"id": i, "rows_sha256": s} for i, s in zip(side_ids, shas)], "boards": boards}
    noise = {"suite_sha256": ssha, "evaluator": "e7", "scorer": "p1", "marked_for_load": {},
             "groups": {"real": {"noise_floor": 0.005, "se_diff": 0.001}}, "floors": {"champion_grid": 0.005},
             "boards": {b: {"T2_spread": G.r6(T.P.E5.sd(boards[b]["T2_by_run"]))} for b in IDS},
             "line_best": {"runs": [{"id": i, "rows_sha256": s} for i, s in zip(side_ids, shas)]}}
    for rel, obj in (("scoreboard/baselines/bar.json", bar), ("scoreboard/noise/noise.json", noise)):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(json.dumps(obj))
    cfg = {"task": "made-up", "line": "toy-line", "mode": mode, "suite": "toy", "bar": "scoreboard/baselines/bar.json",
           "noise": "scoreboard/noise/noise.json", "pin": PIN, "stem": STEM, "rules_file": "runs/referee/toy/rules.json",
           "knew": ["made-up rows: everything"],
           "candidate": {"id": "cand-v1", "version": "cand@v1", "commit": "abc1234", "source": "placer",
                         "runs": cand_ids, "run_reports": [f"scoreboard/reports/{r}.json" for r in cand_ids]},
           "side": {"kind": "bar"} if mode == "verdict" else {
               "kind": "runs", "id": "other-v1", "version": "other@v1", "commit": "51de000", "source": "placer",
               "runs": side_ids, "run_reports": [f"scoreboard/reports/{r}.json" for r in side_ids],
               "published_block": "line_best"}}
    (root / "cfg.json").write_text(json.dumps(cfg))
    return root / "cfg.json"


def call(capsys, *argv):
    capsys.readouterr()
    rc = T.main([str(x) for x in argv])
    return rc, json.loads(capsys.readouterr().out.strip().splitlines()[-1])


def go(root, capsys, side, cand, **kw):
    """rules step, run step: (exit code, the printed summary, the written report or None)."""
    cfg = make(root, side, cand, **kw)
    rc, rules = call(capsys, "rules", "--cfg", cfg, "--root", root)
    assert rc == 0 and rules["rows_opened"] == 0
    rc, line = call(capsys, "run", "--cfg", cfg, "--root", root)
    p = root / (STEM + ".json")
    return rc, line, (json.loads(p.read_text()) if p.exists() else None)


def no_number(line, rep, root):
    """A stop: one key STOP, no report, and the .md still holds only the hashed head."""
    md = (root / (STEM + ".md")).read_text()
    return set(line) == {"STOP"} and rep is None and md == T.V.head_of(md)


# ---- regression: the published verdict, key for key ----

def test_regression_placement_v4_against_the_grid_bar_on_place_v2_key_for_key(tmp_path, capsys):
    pub = json.loads((ROOT / PUBLISHED).read_text())
    runs = [f"placement-v4-place-v2-e7-r{n}" for n in (1, 2, 3)]
    cfg = {"task": "pcb-9hh6 regression", "line": "placement", "mode": "verdict", "suite": "place-v2",
           "suite_sha256": "de7d9abe620190cd286b9f4b40f2ee9d20c14a67a01a0c83e31b07f0448eb75b",
           "bar": "scoreboard/baselines/grid-e7-place-v2.json", "noise": "scoreboard/noise/e7-place-v2.json",
           "pin": PIN, "stem": "out/regression", "rules_file": "out/rules.json",
           "knew": ["everything: placement-v4's place-v2 verdict is published"], "side": {"kind": "bar"},
           "candidate": {"id": "placement-v4", "version": "placement@v4", "commit": "c28ee7c", "source": "placer",
                         "runs": runs, "placed_ref": {"3": 1}, "run_reports": [
                             f"scoreboard/reports/2026-10-12-placement-v4-place-v2-e7-run{n}.json" for n in (1, 2, 3)]}}
    p = tmp_path / "cfg.json"
    p.write_text(json.dumps(cfg))
    assert call(capsys, "rules", "--cfg", p, "--out", tmp_path)[0] == 0
    rc, line = call(capsys, "run", "--cfg", p, "--out", tmp_path)
    assert rc == 0, line
    rep = json.loads((tmp_path / "out/regression.json").read_text())
    # the keys that are this report's own text or names; every other published key must come out equal
    own = {"id", "kind", "task", "date", "line", "rules", "rules_fixed", "checks", "for_the_lead", "floors", "trees",
           "hidden_test", "champions_json", "evaluated_txt", "generated_by"}
    differ = sorted(k for k in pub if k not in own and rep.get(k) != pub[k])
    assert differ == [], f"keys that differ from the published verdict: {differ}"
    for k in ("line_gain", "rule1", "rule2", "rule3", "guard", "per_board", "rules_that_hold", "boards_up_down_same",
              "line_gain_under_the_place_v1_tools_guard", "per_run", "over_the_3_runs", "noisy_boards"):
        assert k in pub and k not in own
    fl, pf = rep["floors"], pub["floors"]
    assert (fl["suite_floor"], fl["candidate_own"], fl["ratio"], fl["candidate_se_diff"],
            fl["candidate_se_diff_run_means"], fl["champion_se_diff"], fl["rules_that_differ_under_the_larger_floor"]
            ) == (pf["champion_grid"], pf["line_best_placement_v4"], pf["ratio"], pf["line_best_se_diff"],
                  pf["line_best_se_diff_run_means"], pf["champion_se_diff"],
                  pf["rules_that_differ_under_the_larger_floor"])
    assert len(rep["for_the_lead"]) == len(pub["for_the_lead"])
    assert line["line_gain"] == pub["line_gain"] and line["line_gain"]["verdict"] == "yes"
    assert call(capsys, "run", "--cfg", p, "--out", tmp_path, "--check")[1]["same_as_stored"] == {
        "out/regression.json": True, "out/regression.md": True}


# ---- made-up rows: m1 to m8, each with its expected word ----

def test_m1_rule_1_exactly_at_its_margin_is_yes(tmp_path, capsys):
    rc, line, rep = go(tmp_path, capsys, flat(0.5), flat(0.51))
    assert rc == 0 and rep["line_gain"]["verdict"] == "yes" and rep["rules_that_hold"] == ["rule 1"]
    assert (rep["rule1"]["threshold"], rep["rule1"]["rise"]) == (0.01, 0.01)
    assert rep["line_gain"]["vs"].startswith("grid packing + the pin (bar scoreboard/baselines/bar.json")


def test_m2_rule_1_short_by_5_millionths_with_no_other_rule_is_no(tmp_path, capsys):
    rc, line, rep = go(tmp_path, capsys, flat(0.5), flat(0.509995))
    assert rc == 0 and rep["line_gain"]["verdict"] == "no" and rep["line_gain"]["rule"] == "no gain rule holds"
    assert rep["rule1"]["rise"] == 0.009995 and rep["rules_that_hold"] == [] and rep["guard"]["holds"] is True


def test_m3_two_candidate_runs_against_a_side_of_three_is_a_stop_with_no_number(tmp_path, capsys):
    rc, line, rep = go(tmp_path, capsys, flat(0.5), flat(0.9), n_cand=2)
    assert rc == 2 and no_number(line, rep, tmp_path)
    assert "2 candidate runs against 3" in line["STOP"] and "no reading from fewer" in line["STOP"]


def test_m4_a_board_missing_from_one_candidate_run_is_a_stop_that_names_the_board(tmp_path, capsys):
    def drop(s_runs, c_runs):
        del c_runs[1][3]
    rc, line, rep = go(tmp_path, capsys, flat(0.5), flat(0.9), mutate=drop)
    assert rc == 2 and no_number(line, rep, tmp_path)
    assert "cand-r2" in line["STOP"] and "toy_3" in line["STOP"]


def test_m5_a_p0_failure_on_one_candidate_row_is_no(tmp_path, capsys):
    cand = flat(0.9, toy_2=[0.9, {"t2": 0.9, "p0": False}, 0.9])
    rc, line, rep = go(tmp_path, capsys, flat(0.5), cand)
    assert rc == 0 and rep["line_gain"]["verdict"] == "no"
    assert rep["line_gain"]["rule"].startswith("guard: a P0 failure on a cand-v1 row")
    assert [(e["run"], e["board"]) for e in rep["guard"]["P0_failures"]] == [(2, "toy_2")]
    assert rep["rule1"]["holds"] is True   # the rise alone would have said yes: the guard decides


@pytest.mark.parametrize("tier,bad", [("T0", {"t0": False}), ("T1", {"t1": 2})])
def test_m6_a_failure_the_side_has_in_every_run_does_not_decide_and_is_reported(tmp_path, capsys, tier, bad):
    side = flat(0.5, toy_1=[dict(bad, t2=0.5)] * 3)
    cand = flat(0.9, toy_1=[0.9, dict(bad, t2=0.9), 0.9])
    rc, line, rep = go(tmp_path, capsys, side, cand)
    g = rep["guard"]
    assert rc == 0 and rep["line_gain"]["verdict"] == "yes" and g["holds"] is True
    assert (g["new_T0_failures"], g["new_T1_failures"]) == ([], [])
    assert [(e["run"], e["board"], e["tier"], e["bar_fails_by_run"]) for e in g["failures_that_are_not_new"]] == [
        (2, "toy_1", tier, [True, True, True])]
    assert rep["line_gain_under_the_place_v1_tools_guard"]["verdict"] == "no" and len(rep["for_the_lead"]) >= 1


@pytest.mark.parametrize("tier,bad", [("T0", {"t0": False}), ("T1", {"t1": 2})])
def test_m7_the_same_failure_when_the_side_has_it_in_2_of_3_runs_is_new_and_no(tmp_path, capsys, tier, bad):
    side = flat(0.5, toy_1=[dict(bad, t2=0.5), dict(bad, t2=0.5), 0.5])
    cand = flat(0.9, toy_1=[0.9, dict(bad, t2=0.9), 0.9])
    rc, line, rep = go(tmp_path, capsys, side, cand)
    g = rep["guard"]
    assert rc == 0 and rep["line_gain"]["verdict"] == "no" and g["holds"] is False
    assert rep["line_gain"]["rule"].startswith("guard: a new T0 or T1 failure on a cand-v1 row")
    new = g["new_T0_failures"] + g["new_T1_failures"]
    assert [(e["run"], e["board"], e["tier"], e["bar_fails_by_run"]) for e in new] == [
        (2, "toy_1", tier, [True, True, False])]
    assert len(g[f"new_{tier}_failures"]) == 1 and g["failures_that_are_not_new"] == []


def test_m8_comparison_mode_label_key_and_margin(tmp_path, capsys):
    # a quarter of what the side's mean leaves (.0075) lies between the floor (.005) and .01: it is the margin
    rc, line, rep = go(tmp_path / "a", capsys, flat(0.97), flat(0.9775), mode="comparison")
    assert rc == 0 and rep["comparison_gain"]["verdict"] == "yes" and rep["comparison_gain"]["label"] == T.LABEL
    assert rep["label"] == T.LABEL == "a comparison, not a verdict and not a promotion"
    assert not [k for k in rep if "line_gain" in k] and not [k for k in line if "line_gain" in k]
    assert (rep["rule1"]["threshold"], rep["rule1"]["rise"], rep["rule1"]["bar_mean_T2"]) == (0.0075, 0.0075, 0.97)
    assert rep["comparison_gain"]["vs"].startswith("other-v1 (other@v1 at 51de000; its 3 runs side-r1")
    assert rep["side"]["published_block"] == "line_best" and len(rep["side"]["per_run"]) == 3
    md = (tmp_path / "a" / (STEM + ".md")).read_text()
    assert f"LABEL: {T.LABEL}" in md and "comparison_gain: {" in md and "line_gain: {" not in md
    # the quarter (.0025) falls below the floor: the suite's floor (.005) is the margin; at it = yes, short of it = no
    rc, line, rep = go(tmp_path / "b", capsys, flat(0.99), flat(0.995), mode="comparison")
    assert (rep["comparison_gain"]["verdict"], rep["rule1"]["threshold"]) == ("yes", 0.005)
    rc, line, rep = go(tmp_path / "c", capsys, flat(0.99), flat(0.994995), mode="comparison")
    assert (rep["comparison_gain"]["verdict"], rep["rule1"]["threshold"]) == ("no", 0.005)
    # the side below .96: the margin is .01
    rc, line, rep = go(tmp_path / "d", capsys, flat(0.5), flat(0.51), mode="comparison")
    assert (rep["comparison_gain"]["verdict"], rep["rule1"]["threshold"]) == ("yes", 0.01)


# ---- the comparison side's own numbers, the guard in comparison mode, the fixed rules ----

def test_comparison_fall_bound_comes_from_the_sides_own_spread(tmp_path, capsys):
    # toy_0: the side's runs .5 .6 .7 (sd .1, bound .3); a fall of .25 lies inside
    side = flat(0.6, toy_0=[0.5, 0.6, 0.7])
    rc, line, rep = go(tmp_path / "a", capsys, side, flat(0.6, toy_0=[0.35] * 3), mode="comparison")
    assert rep["rule3"]["fall_beyond_bound"] == [] and rep["comparison_gain"]["verdict"] == "no"
    assert rep["rule3"]["falls_inside_bound_board_fall_bound"] == [["toy_0", 0.25, 0.3]]
    # toy_1: no spread on the side (bound .03); a fall of .04 lies beyond: not decided
    rc, line, rep = go(tmp_path / "b", capsys, side, flat(0.6, toy_0=[0.6] * 3, toy_1=[0.56] * 3), mode="comparison")
    assert rep["rule3"]["fall_beyond_bound"] == [["toy_1", 0.04, 0.03]]
    assert rep["comparison_gain"]["verdict"] == "not decided"


def test_comparison_guard_reads_the_sides_runs_and_rule_2_lists_the_clean_changes(tmp_path, capsys):
    side = flat(0.9, toy_1=[{"t2": 0.9, "t1": 1}] * 3, toy_4=[1.0] * 3, toy_5=[1.0, 0.9, 0.9])
    cand = flat(0.9, toy_1=[{"t2": 0.9, "t1": 3}] * 3, toy_2=[1.0] * 3, toy_3=[1.0] * 3, toy_4=[1.0, 1.0, 0.95],
                toy_5=[1.0] * 3)
    rc, line, rep = go(tmp_path, capsys, side, cand, mode="comparison")
    assert rep["guard"]["holds"] is True and len(rep["guard"]["failures_that_are_not_new"]) == 3
    r2 = rep["rule2"]
    assert r2["clean_on_candidate_3_of_3_not_on_bar_in_any_run"] == ["toy_2", "toy_3"]
    assert r2["clean_on_bar_in_any_run_not_on_candidate_3_of_3"] == ["toy_4"]
    assert r2["holds"] is False   # toy_4 was clean on the side and is not clean in 3 of 3 here
    assert rep["clean_runs_side_then_candidate_where_they_differ"] == {
        "toy_2": [0, 3], "toy_3": [0, 3], "toy_4": [3, 2], "toy_5": [1, 3]}
    assert rep["became_clean_3_of_3_here_and_in_no_run_of_the_side"] == ["toy_2", "toy_3"]
    assert rep["became_unclean_3_of_3_on_the_side_and_in_no_run_here"] == []
    assert any("more shorts" in x and "toy_1" in x for x in rep["for_the_lead"])


def test_comparison_a_board_clean_in_2_of_3_runs_on_each_side_is_lost_by_rule_2_as_written(tmp_path, capsys):
    side = flat(0.9, toy_6=[1.0, 1.0, 0.9], toy_2=[0.9] * 3, toy_3=[0.9] * 3)
    cand = flat(0.9, toy_6=[1.0, 0.9, 1.0], toy_2=[1.0] * 3, toy_3=[1.0] * 3)
    rc, line, rep = go(tmp_path, capsys, side, cand, mode="comparison")
    r2 = rep["rule2"]   # 2 boards newly clean, but toy_6 (2 of 3 on each side) reads as lost: rule 2 does not hold
    assert r2["clean_on_bar_in_any_run_not_on_candidate_3_of_3"] == ["toy_6"] and r2["holds"] is False
    assert "toy_6" not in rep["clean_runs_side_then_candidate_where_they_differ"]
    assert rep["became_unclean_3_of_3_on_the_side_and_in_no_run_here"] == []
    # toy_2 and toy_3 rise by .10 each: rules 1 and 3 hold, rule 2 does not
    assert rep["comparison_gain"]["verdict"] == "yes" and rep["rules_that_hold"] == ["rule 1", "rule 3"]


def test_comparison_of_placement_v4_with_itself_on_the_published_rows_is_a_null(tmp_path, capsys):
    """Comparison mode on real published rows (no search row): a version against its own 3 runs gains nothing."""
    pub = json.loads((ROOT / PUBLISHED).read_text())
    me = {"id": "placement-v4", "version": "placement@v4", "commit": "c28ee7c", "source": "placer",
          "runs": [f"placement-v4-place-v2-e7-r{n}" for n in (1, 2, 3)],
          "run_reports": [f"scoreboard/reports/2026-10-12-placement-v4-place-v2-e7-run{n}.json" for n in (1, 2, 3)]}
    cfg = {"task": "pcb-9hh6 null", "line": "placement", "mode": "comparison", "suite": "place-v2",
           "bar": "scoreboard/baselines/grid-e7-place-v2.json", "noise": "scoreboard/noise/e7-place-v2.json",
           "pin": PIN, "stem": "out/null", "rules_file": "out/null-rules.json", "knew": ["everything: published rows"],
           "candidate": dict(me), "side": dict(me, kind="runs", published_block="line_best")}
    p = tmp_path / "cfg.json"
    p.write_text(json.dumps(cfg))
    assert call(capsys, "rules", "--cfg", p, "--out", tmp_path)[0] == 0
    rc, line = call(capsys, "run", "--cfg", p, "--out", tmp_path)
    assert rc == 0, line
    rep = json.loads((tmp_path / "out/null.json").read_text())
    assert rep["comparison_gain"]["verdict"] == "no" and rep["comparison_gain"]["rule"] == "no gain rule holds"
    assert rep["rule1"]["rise"] == 0.0 and rep["rule1"]["threshold"] == 0.01
    assert rep["boards_up_down_same"] == [0, 0, 35] and rep["guard"]["holds"] is True
    assert rep["side"]["mean_T2"] == rep["rule1"]["candidate_mean_T2"] == pub["over_the_3_runs"]["mean_T2"]
    assert rep["floors"]["side_own"] == rep["floors"]["candidate_own"] == pub["floors"]["line_best_placement_v4"]
    assert rep["side"]["published_block"] == "line_best" and rep["checks"]["side_rows_sha256_as_published"] is True
    assert rep["clean_runs_side_then_candidate_where_they_differ"] == {}
    # rule 2 as written reads a version's own clean-flip boards as lost against itself (the note's point on rule 2)
    assert rep["rule2"]["clean_on_bar_in_any_run_not_on_candidate_3_of_3"] == pub["rule2"]["candidate_clean_flips"]


def test_comparison_a_new_t1_failure_is_no(tmp_path, capsys):
    cand = flat(0.99, toy_0=[0.99, 0.99, {"t2": 0.99, "t1": 1}])
    rc, line, rep = go(tmp_path, capsys, flat(0.9), cand, mode="comparison")
    assert rc == 0 and rep["comparison_gain"]["verdict"] == "no" and rep["comparison_gain"]["label"] == T.LABEL
    assert rep["comparison_gain"]["rule"].startswith("guard: a new T0 or T1 failure on a cand-v1 row")
    assert [(e["run"], e["board"], e["bar_fails_by_run"]) for e in rep["guard"]["new_T1_failures"]] == [
        (3, "toy_0", [False, False, False])]
    assert rep["rule1"]["holds"] is True and not [k for k in rep if "line_gain" in k]


def test_comparison_stops_when_the_sides_runs_are_not_the_published_ones(tmp_path, capsys):
    cfg = make(tmp_path, flat(0.5), flat(0.9), mode="comparison")
    noise = json.loads((tmp_path / "scoreboard/noise/noise.json").read_text())
    noise["line_best"]["runs"][1]["rows_sha256"] = "0" * 64
    (tmp_path / "scoreboard/noise/noise.json").write_text(json.dumps(noise))
    assert call(capsys, "rules", "--cfg", cfg, "--root", tmp_path)[0] == 0
    rc, line = call(capsys, "run", "--cfg", cfg, "--root", tmp_path)
    assert rc == 2 and set(line) == {"STOP"} and "line_best" in line["STOP"]


def test_rules_step_opens_no_row_and_is_fixed_once(tmp_path, capsys):
    cfg = make(tmp_path, flat(0.5), flat(0.9))
    shutil.rmtree(tmp_path / "runs/eval")          # no row, no bar and no noise file exists at the rules step
    shutil.rmtree(tmp_path / "scoreboard")
    rc, rec = call(capsys, "rules", "--cfg", cfg, "--root", tmp_path)
    assert rc == 0 and rec["rows_opened"] == 0
    head = (tmp_path / (STEM + ".md")).read_text()
    assert "## RULES (written and hashed before the tool read any cand-v1 row)" in head
    assert "- made-up rows: everything" in head and head.endswith(T.MARK_LINE + "\n")
    assert rec["sha256"] == hashlib.sha256(head.encode()).hexdigest()
    rc, again = call(capsys, "rules", "--cfg", cfg, "--root", tmp_path)
    assert rc == 2 and "fixed once" in again["STOP"]
    rc, line = call(capsys, "run", "--cfg", cfg, "--root", tmp_path)   # the inputs are gone: a stop, not a traceback
    assert rc == 2 and set(line) == {"STOP"}


@pytest.mark.parametrize("what", ["cfg", "head", "no_rules"])
def test_run_stops_when_the_cfg_or_the_head_changed_after_the_rules_step(tmp_path, capsys, what):
    cfg = make(tmp_path, flat(0.5), flat(0.9))
    if what != "no_rules":
        assert call(capsys, "rules", "--cfg", cfg, "--root", tmp_path)[0] == 0
    if what == "cfg":
        c = json.loads(cfg.read_text())
        c["candidate"]["runs"] = list(reversed(c["candidate"]["runs"]))
        cfg.write_text(json.dumps(c))
    if what == "head":
        md = tmp_path / (STEM + ".md")
        md.write_text(md.read_text().replace("at least 2 boards", "at least 1 board"))
    rc, line = call(capsys, "run", "--cfg", cfg, "--root", tmp_path)
    assert rc == 2 and set(line) == {"STOP"} and not (tmp_path / (STEM + ".json")).exists()


@pytest.mark.parametrize("edit", [
    lambda c: c.update(mode="comparison"),                       # comparison needs a side of run ids
    lambda c: c.update(stem="../outside/report"),                # no path out of the tree
    lambda c: c.update(bar="/etc/bar.json"),
    lambda c: c["candidate"].pop("source"),
    lambda c: c.update(knew=[]),                                 # 'what I knew' may not be empty
])
def test_cfg_that_is_refused(tmp_path, capsys, edit):
    cfg = make(tmp_path, flat(0.5), flat(0.9))
    c = json.loads(cfg.read_text())
    edit(c)
    cfg.write_text(json.dumps(c))
    rc, line = call(capsys, "rules", "--cfg", cfg, "--root", tmp_path)
    assert rc == 2 and set(line) == {"STOP"} and not (tmp_path / (STEM + ".md")).exists()


@pytest.mark.parametrize("name", ["foreign_run", "report_differs", "loaded_wave", "evaluator"])
def test_row_checks_stop_with_no_number(tmp_path, capsys, name):
    cfg = make(tmp_path, flat(0.5), flat(0.9))
    d = tmp_path / "runs/eval/cand-r2/toy"
    if name == "foreign_run":
        m = json.loads((d / "meta.json").read_text())
        m["key"]["commit"] = "9999999"
        (d / "meta.json").write_text(json.dumps(m))
    if name == "report_differs":
        p = tmp_path / "scoreboard/reports/cand-r2.json"
        rp = json.loads(p.read_text())
        rp["rows"][0]["T2"] = 0.8
        p.write_text(json.dumps(rp))
    if name == "loaded_wave":
        (d / "tree_record.json").write_text(json.dumps({"waves": {"1": {"loaded": True,
                                                                        "same_eval_tree_as_release": True}}}))
    if name == "evaluator":
        rows = [json.loads(x) for x in (d / "rows.jsonl").read_text().splitlines()]
        rows[0]["evaluator"] = "e6"
        (d / "rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert call(capsys, "rules", "--cfg", cfg, "--root", tmp_path)[0] == 0
    rc, line = call(capsys, "run", "--cfg", cfg, "--root", tmp_path)
    assert rc == 2 and set(line) == {"STOP"} and "cand-r2" in line["STOP"]
    assert not (tmp_path / (STEM + ".json")).exists()


def test_check_writes_nothing_then_reads_same_after_the_write(tmp_path, capsys):
    cfg = make(tmp_path, flat(0.5), flat(0.51))
    assert call(capsys, "rules", "--cfg", cfg, "--root", tmp_path)[0] == 0
    rc, line = call(capsys, "run", "--cfg", cfg, "--root", tmp_path, "--check")
    assert rc == 0 and line["written"] is False and set(line["same_as_stored"].values()) == {None}
    assert not (tmp_path / (STEM + ".json")).exists()
    assert call(capsys, "run", "--cfg", cfg, "--root", tmp_path)[0] == 0
    rc, line = call(capsys, "run", "--cfg", cfg, "--root", tmp_path, "--check")
    assert rc == 0 and set(line["same_as_stored"].values()) == {True}


def test_the_tool_names_no_search_run_and_writes_no_published_side_file():
    src = (ROOT / "scoreboard/tools/gain_place_suite_e7.py").read_text()
    assert "joint-search" not in src and "noise_update" not in src
    assert src.count(".write_text(") == 3   # the head, the rules record, the report texts
