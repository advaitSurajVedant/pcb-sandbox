"""Tests of scoreboard/tools/place_v2_search_run.py on made-up rows (no stored run is read)."""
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


def report(rows):
    loads = [{"run": RUN, "wave": str(w), "label": "after", "time": f"2026-10-12 06:{4 * w:02d}:00",
              "pre_time": f"2026-10-12 06:{4 * w - 3:02d}:00", "pre_load1": 1.0, "loadavg": [2.0, 1.0, 1.0]}
             for w in range(1, 13)]
    tree = {"waves": {str(w): {"tree_commit": "abc", "status_porcelain_eval": "", "same_eval_tree_as_release": False,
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
