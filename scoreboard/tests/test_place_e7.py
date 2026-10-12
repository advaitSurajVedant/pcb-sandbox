"""place-v1 under e7 (pcb-cead step 2): the composer's row rule, the twins' stop conditions, the published files."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import compose_place_e7 as CP  # noqa: E402
import gain_joint_search_v2_e7 as GJ  # noqa: E402
import gain_place_e7 as GP  # noqa: E402
import noise_place_e7 as NP  # noqa: E402
import place_e7 as E7  # noqa: E402
import rows_e7  # noqa: E402

HAVE_RUNS = (ROOT / E7.RECORD).exists() and (ROOT / "runs/eval/grid-place-v1-p1-aa1-e7/place-v1/rows.jsonl").exists()
OLD = {"evaluator": "e6", "T0_integrity_ok": True, "T1_shorts": 0, "T2_legal_completion": 0.9, "T3_drc_errors": 2,
       "T4_constraint_violations": 0, "T5_wl_ratio": 1.2, "T5_vias": 3, "T5_runtime_s": 9.0, "clean_pass": False,
       "flags": [], "input": "in.kicad_pcb", "routed": "out.kicad_pcb", "detail": {"shorts": [], "error_types": {"a": 2}}}


def stored(**kw):
    return {"board": "b1", "evaluator": "e6", "P0_ok": True, "tiers": dict(OLD), "sha256": {"placed": "i", "routed": "r"},
            "t1_kinds": {}, "t3_kinds": {"a": 2}} | kw


def scored(**kw):
    t = {k: v for k, v in OLD.items() if k not in ("input", "routed")} | {"evaluator": "e7"} | kw.pop("tiers", {})
    return {"ok": True, "input_sha256": "i", "routed_sha256": "r", "tiers": t, "out": "out/lab"} | kw


def test_a_row_scored_again_takes_the_e7_tiers_and_keeps_the_stored_paths():
    row, src, problem = CP.compose_row(stored(), scored(tiers={"T2_legal_completion": 1.0}), True)
    assert problem is None and row["evaluator"] == "e7" and row["tiers"]["T2_legal_completion"] == 1.0
    assert row["tiers"]["input"] == "in.kicad_pcb" and row["tiers"]["routed"] == "out.kicad_pcb"
    assert src["tier_keys_differ"] == ["T2_legal_completion"] and src["fields_cleared"] == []
    assert row["t3_kinds"] == {"a": 2}


def test_an_equal_e7_vector_is_counted_as_no_difference():
    assert CP.compose_row(stored(), scored(), True)[1]["tier_keys_differ"] == []


@pytest.mark.parametrize("x", [scored(routed_sha256="other"), scored(input_sha256="other"), scored(ok=False)])
def test_a_row_without_a_witness_of_the_same_boards_is_a_problem(x):
    row, src, problem = CP.compose_row(stored(), x, True)
    assert row is None and "no witnessed e7 row" in problem


def test_a_board_with_no_routed_board_keeps_its_p0_row():
    r = stored(P0_ok=False, sha256={"placed": "i"}, tiers={"T2_legal_completion": 0.0})
    row, src, problem = CP.compose_row(r, None, False)
    assert problem is None and row["evaluator"] == "e7" and row["tiers"]["T2_legal_completion"] == 0.0
    assert src["from"].startswith("stored P0 row")


@pytest.mark.parametrize("r,has_file", [(stored(), False), (stored(P0_ok=False), False),
                                        (stored(P0_ok=False, sha256={"placed": "i"}), True)])
def test_a_routed_board_that_was_not_scored_again_is_a_problem(r, has_file):
    row, src, problem = CP.compose_row(r, None, has_file)
    assert row is None and "no row scored again" in problem


def test_kinds_are_cleared_when_the_e7_error_types_differ():
    x = scored(tiers={"T3_drc_errors": 0, "detail": {"shorts": [], "error_types": {}}})
    row, src, _ = CP.compose_row(stored(), x, True)
    assert row["t3_kinds"] is None and row["t1_kinds"] == {} and src["fields_cleared"] == ["t3_kinds"]


def test_swap_stops_on_a_label_that_is_missing_or_double():
    assert E7.swap("a p1 b", "p1", "e7") == "a e7 b"
    for text in ("a b", "p1 p1"):
        with pytest.raises(ValueError):
            E7.swap(text, "p1", "e7")


def tree(tmp_path, rows=b'{"board": "b1"}\n', differs=None):
    d = tmp_path / "runs/eval/runX-e7/place-v1"
    d.mkdir(parents=True)
    (d / "rows.jsonl").write_bytes(rows)
    rec = {"runs": [{"id": "runX-e7", "stored": "runX", "rows": 1, "rows_scored_again": 1,
                     "rows_sha256": E7.sha(b'{"board": "b1"}\n'), "tier_vector_differs_from_stored": differs or {},
                     "summary_keys_that_differ_from_stored": {}}]}
    (tmp_path / "rec.json").write_text(json.dumps(rec))
    return tmp_path


def test_record_accepts_the_composers_rows_and_names_any_other_bytes(tmp_path):
    problems = []
    assert list(E7.record(["runX-e7"], problems, tree(tmp_path), "rec.json")) == ["runX-e7"] and problems == []
    (tmp_path / "runs/eval/runX-e7/place-v1/rows.jsonl").write_bytes(b'{"board": "b1", "edited": 1}\n')
    E7.record(["runX-e7"], problems, tmp_path, "rec.json")
    assert len(problems) == 1 and "not the composed file" in problems[0]
    E7.record(["runY-e7"], problems, tmp_path, "rec.json")
    assert len(problems) == 2
    assert E7.record(["runX-e7"], problems, tmp_path, "absent.json") == {} and len(problems) == 3


def test_a_changed_board_the_request_did_not_name_is_named(tmp_path):
    root = tree(tmp_path, differs={"PWRmeter_PWMeter": ["T3_drc_errors"], "other_board": ["clean_pass"]})
    mv = E7.e6_to_e7(E7.record(["runX-e7"], [], root, "rec.json"))
    assert mv["boards_that_differ"] == ["PWRmeter_PWMeter", "other_board"]
    assert mv["differ_and_not_named_by_the_request"] == ["other_board"]
    (root / "runs/referee/e7-step3").mkdir(parents=True)
    (root / rows_e7.PLACE_RECORD).write_text((root / "rec.json").read_text())
    run = rows_e7.place_e6_to_e7(root)["runs"][0]
    assert run["rows_that_differ"] == 2 and run["not_named_by_the_request"] == ["other_board"]
    assert rows_e7.place_e6_to_e7(tmp_path / "nowhere") is None


def test_rules_copied_fails_on_one_changed_byte(tmp_path):
    a, b = tmp_path / "a.md", tmp_path / "b.md"
    a.write_text("# p1\n## RULES\nrule 1: +.01\n<!-- results below: x -->\nold\n")
    b.write_text("# e7\n## RULES\nrule 1: +.01\n<!-- results below: y -->\nnew\n")
    assert E7.rules_copied(b, a)
    b.write_text("# e7\n## RULES\nrule 1: +.02\n<!-- results below: y -->\nnew\n")
    assert not E7.rules_copied(b, a)
    assert not E7.rules_copied(tmp_path / "absent.md", a)


def test_the_twins_read_e7_runs_and_cannot_write_the_p1_files():
    assert NP.P.GRID_RUNS == [f"grid-place-v1-p1-aa{i}-e7" for i in (1, 2, 3)] and NP.P.EVALUATOR == "e7"
    assert all(not x.endswith("-e7") for x in NP.STORED) and len(NP.STORED) == 6
    assert {NP.P.NOISE, NP.P.BAR, NP.P.REPORT}.isdisjoint({E7.P1_NOISE, E7.P1_BAR, E7.P1_NOISE_REPORT})
    assert GP.G.CAND["runs"] == [E7.cid(x) for x in GP.STORED] and str(GP.G.STEM).endswith("-e7")
    assert GP.G.BAR_FILE == ROOT / E7.BAR and GP.G.NOISE_FILE == ROOT / E7.NOISE


def test_the_old_report_tool_is_the_pinned_copy_and_a_changed_pin_stops(monkeypatch):
    assert E7.sha((ROOT / GJ.OLD_TOOL).read_bytes()) == GJ.OLD_TOOL_SHA256
    monkeypatch.setattr(GJ, "OLD_TOOL_SHA256", "0" * 64)
    with pytest.raises(GJ.Stop, match="pinned copy"):
        GJ.old_tool()


@pytest.mark.skipif(not HAVE_RUNS, reason="the composed run folders are under runs/ (git-ignored)")
def test_the_gain_twins_stop_when_the_rules_are_not_the_p1_reports(monkeypatch):
    monkeypatch.setattr(GP.E7, "rules_copied", lambda *a: False)
    with pytest.raises(GP.G.Stop, match="RULES"):
        GP.build()
    monkeypatch.setattr(GJ.E7, "rules_copied", lambda *a: False)
    with pytest.raises(GJ.Stop, match="RULES"):
        GJ.build()


@pytest.mark.skipif(not HAVE_RUNS, reason="the composed run folders are under runs/ (git-ignored)")
def test_the_old_report_tool_reads_each_e7_file_once():
    J, hits, redirect, stored_ids = GJ.old_tool()
    assert J.RUN == stored_ids["RUN"] + "-e7" and J.RR == stored_ids["RR"] + "-e7" and len(redirect) == 3
    assert J.jl(ROOT / E7.P1_BAR)["release"] == "e7" and sum(hits.values()) == 1


def test_published_floor_and_bar_follow_the_rules():
    noise, bar = json.loads((ROOT / E7.NOISE).read_text()), json.loads((ROOT / E7.BAR).read_text())
    se = noise["groups"]["real"]["se_diff"]
    assert noise["release"] == "e7" and noise["floors"]["champion_grid"] == max(round(2.5 * se, 6), 0.005)
    assert bar["release"] == "e7" and len(bar["boards"]) == 34 and [e["id"] for e in bar["runs"]] == NP.P.GRID_RUNS
    means = [sum(b["T2_by_run"]) / 3 for b in bar["boards"].values()]
    assert all(len(b["T2_by_run"]) == 3 for b in bar["boards"].values())
    assert bar["mean_T2"] == pytest.approx(sum(means) / 34, abs=1e-6)


@pytest.mark.parametrize("stem", [GP.E7_STEM, GJ.E7_STEM])
def test_published_gain_reports_carry_the_record_and_the_copied_rules(stem):
    rep = json.loads((ROOT / (stem + ".json")).read_text())
    lg = rep["line_gain"]
    assert set(lg) == {"verdict", "rule", "vs"} and lg["verdict"] in ("yes", "no") and E7.BAR in lg["vs"]
    assert rep["evaluator"] == "e7" and rep["task"] == "pcb-cead" and rep["checks_replaced"] == E7.CHECKS_REPLACED
    assert E7.rules_copied(ROOT / (stem + ".md"), ROOT / (stem[:-2] + "p1.md"))
    assert rep["e6_to_e7"]["differ_and_not_named_by_the_request"] == []


def test_the_placement_v4_report_records_the_hidden_tests_answer_and_only_the_answer():
    """pcb-z8hh: the record is the tool's three words; the count, run id and times stand in the note beside it."""
    rep = json.loads((ROOT / (GP.E7_STEM + ".json")).read_text())
    ht = rep["hidden_test"]
    assert ht == GP.HIDDEN_TEST and set(ht) == {"decision", "need", "answer"}
    assert ht == {"decision": "gate3-placement-v4", "need": "better", "answer": "yes"}
    assert rep["hidden_test_note"] == GP.HIDDEN_NOTE and rep["hidden_test_task"] == "pcb-z8hh"
    assert "gate3-placement-v4-20261011-174956" in rep["hidden_test_note"] and "2 of 4" in rep["hidden_test_note"]
    assert "not decided here" in rep["gate3"] and rep["champions_json"].startswith("unchanged")
    assert rep["task"] == "pcb-cead" and rep["line_gain"]["verdict"] == "yes"   # the verdict is the first task's
    md = (ROOT / (GP.E7_STEM + ".md")).read_text()
    assert md.count("hidden_test: " + json.dumps(ht) + "\n") == 1 and md.count(GP.HIDDEN_NOTE) == 1
    assert "hidden_test: not asked" not in md


def test_the_joint_search_v2_report_records_the_hidden_tests_answer_and_only_the_answer():
    """pcb-ne85: the record is the tool's three words; the count, run id, times and the answer's limits stand in the
    note beside it."""
    rep = json.loads((ROOT / (GJ.E7_STEM + ".json")).read_text())
    ht = rep["hidden_test"]
    assert ht == GJ.HIDDEN_TEST and set(ht) == {"decision", "need", "answer"}
    assert ht == {"decision": "gate3-joint-search-v2", "need": "better", "answer": "yes"}
    note = rep["hidden_test_note"]
    assert note == GJ.HIDDEN_NOTE and rep["hidden_test_task"] == "pcb-ne85"
    assert "gate3-joint-search-v2-20261012-091451" in note and "3 of 4" in note
    # the limits the order asked for: the weak reference, the load, the human's sentence, the wait for place-v2
    assert "8 of 34" in note and "says little about the search against the plain placer" in note
    assert "above 2" in note and "7b180e6" in note and "waits for the search's runs on place-v2" in note
    assert "not decided here" in rep["gate3"] and rep["champions_json"].startswith("unchanged")
    assert rep["task"] == "pcb-cead" and rep["line_gain"]["verdict"] == "yes"   # the verdict is the first task's
    md = (ROOT / (GJ.E7_STEM + ".md")).read_text()
    assert md.count("hidden_test: " + json.dumps(ht) + "\n") == 1 and md.count(GJ.HIDDEN_NOTE) == 1
    assert "Hidden test: not asked" not in md and md.count("- gate3: " + rep["gate3"]) == 1


@pytest.mark.parametrize("mod", ["GP", "GJ"])
def test_the_hidden_test_note_holds_no_score(mod):
    """Per-board results and means stay in the tool: the note may name counts, ids and times, never a T2 figure."""
    import re
    note = {"GP": GP, "GJ": GJ}[mod].HIDDEN_NOTE
    assert not re.search(r"\d?\.\d{3,}", note) and "mean T2 0" not in note and "mean_t2" not in note
    assert re.search(r"Boards in the verdict: \d+\.", note)
