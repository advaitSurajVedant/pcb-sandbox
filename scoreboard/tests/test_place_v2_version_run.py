"""Tests of scoreboard/tools/place_v2_version_run.py on made-up rows (no stored run is read)."""
import copy
import importlib.util
from pathlib import Path

_p = Path(__file__).resolve().parents[1] / "tools/place_v2_version_run.py"
_s = importlib.util.spec_from_file_location("place_v2_version_run", _p)
V = importlib.util.module_from_spec(_s)
_s.loader.exec_module(V)

RUN, IDS = "placement-v4-place-v2-e7-r1", [f"b{i:02d}" for i in range(35)]


def row(b, t2=1.0, clean=True):
    return {"board": b, "P0_ok": True, "P0_reasons": [], "scorer": "p1", "evaluator": "e7",
            "placer": {"status": "ok", "wall_s": 1.0}, "router": {"status": "ok", "wall_s": 50.0},
            "tiers": {"T0_integrity_ok": True, "T1_shorts": 0, "T2_legal_completion": t2, "T3_drc_errors": 0,
                      "clean_pass": clean, "flags": [], "detail": {}}}


def case():
    rows = [row(b) for b in IDS]
    rows[3] = row("b03", 0.5, False)
    loads = [{"run": RUN, "wave": str(w), "label": "after", "time": f"2026-10-12 06:{4 * w:02d}:00",
              "pre_time": f"2026-10-12 06:{4 * w - 3:02d}:00", "pre_load1": 1.0, "loadavg": [2.0, 1.0, 1.0]}
             for w in range(1, 13)]
    tree = {"waves": {str(w): {"tree_commit": "abc", "status_porcelain_eval": "", "same_eval_tree_as_release": True,
                               "post_tree_clean": True} for w in range(1, 13)}}
    summary = {"n": 35, "scored_now": 0, "mean_T2": round(34.5 / 35, 6), "clean": 34, "P0_fails": 0}
    meta = {"key": {"suite": "place-v2", "manifest_sha256": "x", "source": "placer", "scorer": "p1",
                    "commit": "c28ee7c", "cmd": ["placer"], "placer_cap_s": 300}}
    return {"rows": rows, "summary": summary, "meta": meta, "tree": tree, "loads": loads, "tsv": [], "e0": {}}


def build(c):
    return V.build(RUN, 1, c["rows"], c["summary"], c["meta"], c["tree"], c["loads"], IDS, "x", c["tsv"], c["e0"])


def test_complete_run_has_no_failed_check():
    rep = build(case())
    assert rep["checks_failed"] == [] and rep["complete_run_for_the_verdict"] is True
    assert rep["mean_T2"] == round(34.5 / 35, 6) and rep["clean"] == 34 and rep["P0_pass"] == 35
    assert len(rep["load"]["waves"]) == 12 and rep["rows"][3]["wave"] == "2" and rep["rows"][34]["wave"] == "12"
    assert rep["longest_router"]["seconds"] == 50.0 and rep["wall"]["wall_min"] == 47.0
    assert "run 1" in V.markdown(rep) and "LOADED waves: none" in V.markdown(rep)


def test_censored_row_is_a_stop_row():
    c = case()
    c["rows"][7]["router"]["status"] = "timeout"
    rep = build(c)
    assert rep["stop_rows"] == ["b07"] and "no_censored_error_or_missing_row" in rep["checks_failed"]
    assert rep["complete_run_for_the_verdict"] is False


def test_missing_row_and_error_rows_are_named():
    c = case()
    c["rows"][9]["tiers"]["detail"] = {"error": "boom"}
    c["rows"][10]["scorer_error"] = "x"
    del c["rows"][20]
    rep = build(c)
    assert rep["named_rows"]["board_not_found (no row)"] == ["b20"]
    assert rep["stop_rows"] == ["b09", "b10", "b20"] and "rows_35_in_suite_order" in rep["checks_failed"]


def test_p0_failure_is_named_with_its_reasons():
    c = case()
    c["rows"][5].update(P0_ok=False, P0_reasons=["courtyard overlap"])
    c["rows"][5]["tiers"].update(T2_legal_completion=0.0, clean_pass=False)
    c["summary"].update(P0_fails=1, mean_T2=round(33.5 / 35, 6), clean=33)
    rep = build(c)
    assert rep["named_rows"]["P0_fail [board, reasons]"] == [["b05", ["courtyard overlap"]]]
    assert rep["P0_pass"] == 34 and rep["checks_failed"] == []


def test_loaded_by_post_reading_inside_sample_and_gap_sample_within_60_s():
    c = case()
    c["loads"][0]["loadavg"] = [20.5, 1.0, 1.0]                       # wave 1: post reading
    c["tsv"] = [["2026-10-12T06:06:30", 25.0],                         # inside wave 2 (06:05 to 06:08)
                ["2026-10-12T06:12:59", 30.0],                         # 59 s after wave 3's end (06:12)
                ["2026-10-12T06:49:01", 40.0],                         # 61 s after wave 12's end: counts for no wave
                ["2026-10-12T06:22:30", 20.0]]                         # inside wave 6, not above 20
    rep = build(c)
    assert rep["load"]["loaded_waves"] == ["1", "2", "3"]
    assert "no_loaded_wave" in rep["checks_failed"] and rep["complete_run_for_the_verdict"] is False
    assert [r["board"] for r in rep["rows"] if r["loaded_wave"]] == IDS[:9]


def test_start_above_the_limit_and_missing_e0_fail_a_check():
    c = case()
    c["loads"][4]["pre_load1"] = 6.0
    c["e0"] = {"b02": ["routed_drc.json"]}
    rep = build(c)
    assert set(rep["checks_failed"]) == {"every_wave_started_under_the_limit", "e0_files_kept_for_every_board"}


def test_summary_mismatch_and_wrong_commit_fail_a_check():
    c = case()
    c["summary"]["scored_now"] = 3
    c["meta"]["key"]["commit"] = "cd0d4e3"
    rep = build(copy.deepcopy(c))
    assert set(rep["checks_failed"]) == {"closing_call_scored_0_of_35", "meta_placer_commit_and_scorer"}
