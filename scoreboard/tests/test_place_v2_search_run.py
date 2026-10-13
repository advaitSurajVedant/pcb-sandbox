"""Tests of scoreboard/tools/place_v2_search_run.py on made-up rows (no stored run is read)."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path

_p = Path(__file__).resolve().parents[1] / "tools/place_v2_search_run.py"
_s = importlib.util.spec_from_file_location("place_v2_search_run", _p)
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)

RUN, IDS = "joint-search-v2-place-v2-e7-r1", [f"b{i:02d}" for i in range(35)]
OTHER = {"b05": "icm4", "b06": "icm4", "b20": "spread0", "b30": "spread3"}


def row(b, t2=1.0, clean=True):
    sha = f"new-{b}" if b in OTHER else f"ref-{b}"
    return {"board": b, "P0_ok": True, "P0_reasons": [], "scorer": "p1", "evaluator": "e7", "sha256": {"placed": sha},
            "placer": {"status": "ok", "wall_s": 200.0}, "router": {"status": "ok", "wall_s": 50.0},
            "tiers": {"T0_integrity_ok": True, "T1_shorts": 0, "T2_legal_completion": t2, "T3_drc_errors": 0,
                      "clean_pass": clean, "flags": [], "detail": {}}}


def case():
    rows = [row(b) for b in IDS]
    logs = {b: {"returned": OTHER.get(b, "v4-spread2"), "out_sha": rows[i]["sha256"]["placed"], "seconds": 200.0,
                "value": [9, 9, 9], "trials": [{"setting": "v4-spread2", "value": [9, 9, 9]}, {"setting": "icm4"}]}
            for i, b in enumerate(IDS)}
    return rows, logs, {b: f"ref-{b}" for b in IDS}


def report(rows, commits=("abc", "abc")):
    loads = [{"run": RUN, "wave": str(w), "label": "after", "time": f"2026-10-12 06:{4 * w:02d}:00",
              "pre_time": f"2026-10-12 06:{4 * w - 3:02d}:00", "pre_load1": 1.0, "loadavg": [2.0, 1.0, 1.0]}
             for w in range(1, 13)]
    tree = {"waves": {str(w): {"tree_commit": commits[w > 6], "status_porcelain_eval": "",
                               "same_eval_tree_as_release": False,
                               "tree_rule_ok": True, "post_tree_clean": True} for w in range(1, 13)}}
    summary = {"n": 35, "scored_now": 0, "mean_T2": 1.0, "clean": 35, "P0_fails": 0}
    meta = {"key": {"suite": "place-v2", "manifest_sha256": "x", "source": "placer", "scorer": "p1",
                    "commit": "4caa5f96e49c", "cmd": ["search"], "placer_cap_s": 300}}
    return S.V.build(RUN, 1, rows, summary, meta, tree, loads, IDS, "x", [], {}, cfg=S.CFG)


def test_the_published_placer_tool_keeps_its_own_configuration():
    assert S.V.CFG["version"] == "placement-v4" and S.V.CFG["commit"] == "c28ee7c" and len(S.V.CFG["runs"]) == 3
    assert S.CFG["version"] == "joint-search-v2" and S.CFG["commit"] == "4caa5f9" and S.CFG["bead"] == "pcb-n4o3"
    assert [S.CFG[k] for k in ("wave_size", "start_below", "loaded_above", "gap_s")] == \
        [S.V.CFG[k] for k in ("wave_size", "start_below", "loaded_above", "gap_s")]


def test_last_line_takes_the_last_json_object_and_skips_broken_lines():
    text = 'start\n{"returned": "icm4"}\nnoise\n{"returned": "v4-spread2", "trials": []}\n{broken\n[1, 2]\n'
    assert S.last_line(text) == {"returned": "v4-spread2", "trials": []}
    assert S.last_line("no record here\n") == {} and S.last_line("") == {}


def test_complete_search_block_counts_settings_and_holds_its_checks():
    rows, logs, ref = case()
    sb = S.search_block(IDS, rows, logs, ref)
    assert all(sb["checks"].values()) and len(sb["checks"]) == 3
    assert sb["returned_state0"] == 31 and sb["returned_another_setting"] == 4
    assert sb["returned_counts"] == {"v4-spread2": 31, "icm4": 2, "spread0": 1, "spread3": 1}
    assert sb["boards"][5] == {"board": "b05", "returned": "icm4", "trials": 2, "search_s": 200.0,
                               "placed_equals_reference": False}


def test_the_search_value_is_never_carried_into_the_block():
    rows, logs, ref = case()
    assert "9, 9, 9" not in json.dumps(S.search_block(IDS, rows, logs, ref)) and "9, 9, 9" in json.dumps(logs)


def test_a_state0_board_with_another_placement_fails_the_check_and_is_named():
    rows, logs, ref = case()
    rows[2]["sha256"]["placed"] = logs["b02"]["out_sha"] = "moved"
    sb = S.search_block(IDS, rows, logs, ref)
    assert sb["checks"]["state0_boards_placed_equal_placement_v4"] is False
    assert sb["state0_boards_that_differ_from_reference"] == ["b02"]
    assert sb["checks"]["placed_board_is_the_search_output"] is True


def test_another_setting_may_differ_or_equal_the_reference_without_failing():
    rows, logs, ref = case()
    rows[5]["sha256"]["placed"] = logs["b05"]["out_sha"] = "ref-b05"
    sb = S.search_block(IDS, rows, logs, ref)
    assert all(sb["checks"].values())
    assert sb["another_setting_with_the_reference_board (information)"] == ["b05"]


def test_scored_board_that_is_not_the_search_output_fails():
    rows, logs, ref = case()
    logs["b07"]["out_sha"] = "something else"
    sb = S.search_block(IDS, rows, logs, ref)
    assert sb["checks"]["placed_board_is_the_search_output"] is False and sb["placed_not_the_search_output"] == ["b07"]


def test_no_record_fails_on_an_ok_row_and_is_only_named_on_a_stopped_search():
    rows, logs, ref = case()
    logs["b09"] = {}
    sb = S.search_block(IDS, rows, logs, ref)
    assert sb["no_search_record"] == ["b09"] and sb["checks"]["search_record_for_every_placer_ok_row"] is False
    rows[9]["placer"]["status"] = "timeout"
    sb = S.search_block(IDS, rows, logs, ref)
    assert sb["no_search_record"] == ["b09"] and all(sb["checks"].values())


def test_report_with_the_search_block_is_complete_and_says_by_what_it_counts():
    rows, logs, ref = case()
    rep = S.add_search(report(rows), S.search_block(IDS, rows, logs, ref))
    assert rep["checks_failed"] == [] and rep["complete_run_for_the_verdict"] is True
    assert rep["version"] == "joint-search-v2" and rep["placer_commit"] == "4caa5f9" and rep["bead"] == "pcb-n4o3"
    assert rep["tree"]["counts_by_tree_rule"] is True and rep["tree"]["ruling"] == S.TREE_RULING
    assert rep["rows"][5]["returned"] == "icm4" and rep["rows"][0]["returned"] == "v4-spread2"
    md = S.markdown(rep)
    assert "state 0 (v4-spread2) returned on 31 of 35 boards, another setting on 4" in md
    assert "by sha256: all" in md and md.rstrip().split("\n")[-1].startswith("- Closing checks: 19, failed: none")


def test_a_failed_search_check_makes_the_run_incomplete():
    rows, logs, ref = case()
    rows[2]["sha256"]["placed"] = logs["b02"]["out_sha"] = "moved"
    rep = S.add_search(report(rows), S.search_block(IDS, rows, logs, ref))
    assert rep["checks_failed"] == ["state0_boards_placed_equal_placement_v4"]
    assert rep["complete_run_for_the_verdict"] is False and "NO (differ: b02)" in S.markdown(rep)


def test_a_run_that_is_not_listed_stops_before_any_file_is_read(capsys):
    assert S.CFG["runs"] == {} or 99 not in S.CFG["runs"]
    assert S.main(["99"]) == 2 and "not in CFG" in capsys.readouterr().out


# --- a run of two Referee steps (CFG["split"]) -------------------------------------------------------------------
LINE = b'{"board": "b00"}\n'


def split_case():
    names = [str(w) for w in range(1, 13)]
    waves = {w: {"tree_commit": "aaa" if int(w) <= 6 else "bbb", "status_porcelain_eval": "",
                 "same_eval_tree_as_release": False, "tree_rule_ok": True, "post_tree_clean": True,
                 "pre_time": f"2026-10-12 {15 + (int(w) > 6)}:{4 * int(w):02d}:00",
                 "post_time": f"2026-10-12 {15 + (int(w) > 6)}:{4 * int(w) + 3:02d}:00"} for w in names}
    steps = [{"not_as_written": [], "head": "aaa", "time": "2026-10-12 15:01:00"},
             {"not_as_written": [], "head": "bbb", "time": "2026-10-12 16:20:00"}]
    pres = {w: {"not_as_written": [], "jobs_running": []} for w in names}
    fulls = [{"label": f"after-{w}", "not_as_written": [], "tree_rule_ok": True, "status_eval_router": "",
              "search_tree_not_commit": [], "search_fr_keepout_not_the_pins": []} for w in range(6, 13)]
    head = LINE * 18
    files = {f"b{i:02d}/{f}": f"h{i}{f}" for i in range(18)
             for f in ("placed.kicad_pcb", "routed.kicad_pcb", "p0.json")}
    witness = {"time": "2026-10-12 15:30:00", "boards": 18,
               "rows_prefix": {"bytes": len(head), "lines": 18, "sha256": hashlib.sha256(head).hexdigest()},
               "sha256": {**files, "b00/router.log": "x", "b00/fr-work/a.json": "y"}}
    ids = {c: {p: f"id-{p}" for p in S.MAIN_TREE_PATHS} for c in ("aaa", "bbb")}
    return dict(last=6, names=names, waves=waves, steps=steps, pres=pres, fulls=fulls, witness=witness,
                rows_bytes=LINE * 35, counted_now=dict(files), tree_ids=ids, plan_cmd="search --budget-s 300",
                meta_cmd=["search", "--budget-s", "300"])


def failed(change):
    c = split_case()
    change(c)
    return sorted(k for k, v in S.split_block(**c)["checks"].items() if not v)


def test_split_run_with_every_condition_holds_eight_checks_and_names_its_steps():
    sb = S.split_block(**split_case())
    assert len(sb["checks"]) == 8 and all(v is True for v in sb["checks"].values())
    assert [s["commit"] for s in sb["steps"]] == [["aaa"], ["bbb"]] and sb["between_the_steps_min"] == 61.0
    assert [s["waves"] for s in sb["steps"]] == ["1 to 6", "7 to 12"] and sb["first_half"]["counted_files"] == 54
    assert S.CFG["split"] == {1: 6, 2: 6, 3: 6} and S.REPLACED_ON_A_SPLIT_RUN == ("tree_one_commit_clean_eval",)


def test_split_run_a_second_commit_inside_a_step_fails():
    f = failed(lambda c: c["waves"]["9"].update(tree_commit="ccc"))
    assert "split_one_commit_in_each_step" in f and "split_main_tree_paths_equal_at_the_steps_commits" in f


def test_split_run_a_wave_with_an_eval_edit_or_without_the_tree_rule_fails():
    one = ["split_every_wave_clean_eval_and_tree_rule"]
    assert failed(lambda c: c["waves"]["3"].update(status_porcelain_eval=" M eval/metrics.py")) == one
    assert failed(lambda c: c["waves"]["11"].update(tree_rule_ok=False)) == one
    assert failed(lambda c: c["waves"]["2"].update(post_tree_clean=False)) == one


def test_split_run_a_main_tree_path_that_differs_between_the_steps_fails():
    one = ["split_main_tree_paths_equal_at_the_steps_commits"]
    for p in S.MAIN_TREE_PATHS:
        assert failed(lambda c, p=p: c["tree_ids"]["bbb"].update({p: "other"})) == one
    assert failed(lambda c: c["tree_ids"]["bbb"].update(eval=None)) == one
    assert failed(lambda c: [c["tree_ids"][k].update(eval=None) for k in ("aaa", "bbb")]) == one
    assert failed(lambda c: c["tree_ids"].pop("bbb")) == one


def test_split_run_a_step_start_check_that_did_not_pass_or_is_missing_or_late_fails():
    one = ["split_step_start_check_passed_in_both_steps"]
    assert failed(lambda c: c["steps"][1].update(not_as_written=["placer_tree"])) == one
    assert failed(lambda c: c["steps"][1].update(head="aaa")) == one
    assert failed(lambda c: c["steps"][1].update(time="2026-10-12 16:40:00")) == one
    assert failed(lambda c: c["steps"].pop()) == one
    assert failed(lambda c: c["steps"].__setitem__(0, None)) == one


def test_split_run_a_reading_that_is_missing_or_not_as_written_fails():
    one = ["split_every_pre_and_full_reading_as_written"]
    assert failed(lambda c: c["pres"]["4"].update(not_as_written=["pin_tree"])) == one
    assert failed(lambda c: c["fulls"].pop(3)) == one
    assert failed(lambda c: c["fulls"][0].update(tree_rule_ok=False)) == one
    assert failed(lambda c: c["fulls"][6].update(search_tree_not_commit=["router/x.py"])) == one
    assert failed(lambda c: c["fulls"][2].update(status_eval_router=" M router/a.py")) == one
    assert failed(lambda c: c["pres"].pop("12")) == sorted(one + ["split_no_other_job_at_a_wave_start"])


def test_split_run_a_changed_first_half_fails_and_an_uncounted_file_does_not():
    one = ["split_first_half_bytes_unchanged"]
    assert failed(lambda c: c.update(rows_bytes=b"x" + c["rows_bytes"][1:])) == one
    assert failed(lambda c: c.update(rows_bytes=LINE * 17)) == one
    assert failed(lambda c: c["counted_now"].update({"b03/routed.kicad_pcb": "moved"})) == one
    assert failed(lambda c: c["counted_now"].pop("b17/p0.json")) == one
    assert failed(lambda c: c["counted_now"].update({"b00/new.json": "n"})) == one
    assert failed(lambda c: c["witness"].update(sha256={})) == one
    assert failed(lambda c: c["witness"].update(boards=17)) == one
    assert failed(lambda c: c["witness"]["sha256"].update({"b00/router.log": "later", "b00/fr-work/a.json": "z"})) == []
    assert failed(lambda c: c.update(rows_bytes=c["rows_bytes"] + LINE)) == []


def test_split_run_another_command_or_another_job_fails():
    assert failed(lambda c: c.update(meta_cmd=["search", "--budget-s", "600"])) == ["split_command_is_the_plans"]
    assert failed(lambda c: c.update(plan_cmd="")) == ["split_command_is_the_plans"]
    assert failed(lambda c: c["pres"]["8"].update(jobs_running=["e7-aa"])) == ["split_no_other_job_at_a_wave_start"]
    assert failed(lambda c: c["pres"]["8"].pop("jobs_running")) == ["split_no_other_job_at_a_wave_start"]


def two_commit_report():
    rows, logs, ref = case()
    rep = copy.deepcopy(S.add_search(report(rows, commits=("aaa", "bbb")), S.search_block(IDS, rows, logs, ref)))
    assert rep["checks_failed"] == ["tree_one_commit_clean_eval"]  # what the version tool reads on two commits
    return rep


def test_a_run_of_two_commits_that_is_not_split_stays_incomplete():
    assert two_commit_report()["complete_run_for_the_verdict"] is False


def test_a_split_run_is_complete_by_the_split_checks_and_keeps_the_replaced_value_in_sight():
    rep = S.add_split(two_commit_report(), S.split_block(**split_case()))
    assert rep["checks_failed"] == [] and rep["complete_run_for_the_verdict"] is True
    assert "tree_one_commit_clean_eval" not in rep["checks"] and len(rep["checks"]) == 19 - 1 + 8
    rc = rep["split_run"]["replaced_check"]
    assert rc["tree_one_commit_clean_eval"] is False and len(rc["replaced_by"]) == 8
    assert "only after" in rc["note"] and "mean T2" in rc["note"] and "For the lead to overrule" in rc["note"]
    assert rep["split_run"]["ruling"] == S.SPLIT_RULING and "checks" not in rep["split_run"]
    md = S.markdown(rep)
    assert "A RUN OF TWO REFEREE STEPS: waves 1 to 6 at commit aaa" in md and "Split checks (8): all hold" in md
    assert "Replaced on this run: tree_one_commit_clean_eval (reads False)" in md
    assert md.rstrip().split("\n")[-1].startswith("- Closing checks: 26, failed: none")


def test_a_split_run_with_a_failed_split_check_stays_incomplete_and_says_so():
    c = split_case()
    c["counted_now"]["b03/placed.kicad_pcb"] = "moved"
    rep = S.add_split(two_commit_report(), S.split_block(**c))
    assert rep["checks_failed"] == ["split_first_half_bytes_unchanged"] and not rep["complete_run_for_the_verdict"]
    md = S.markdown(rep)
    assert "Split checks (8): FAILED: split_first_half_bytes_unchanged" in md
    assert "unchanged since 2026-10-12 15:30:00: NO" in md


def test_a_split_run_keeps_every_other_failed_check_of_the_version_tool():
    rep = two_commit_report()
    rep["checks"]["no_loaded_wave"] = False
    rep = S.add_split(rep, S.split_block(**split_case()))
    assert rep["checks_failed"] == ["no_loaded_wave"] and rep["complete_run_for_the_verdict"] is False


def test_counted_files_are_the_boards_and_the_json_files_directly_in_a_board_folder():
    assert S.counted("b/placed.kicad_pcb") and S.counted("b/routed.kicad_pcb") and S.counted("b/p0_drc.json")
    assert not S.counted("b/router.log") and not S.counted("b/fr-work/x.json") and not S.counted("rows.jsonl")
