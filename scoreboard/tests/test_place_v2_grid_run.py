"""scoreboard/tools/place_v2_grid_run.py: the report of one place-v2 grid run (pcb-t27j). Made-up rows only."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("place_v2_grid_run", ROOT / "scoreboard/tools/place_v2_grid_run.py")
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)

IDS = [f"b{i:02d}" for i in range(35)]
SHA = "ab" * 32
RUN = "grid-x"


def row(b, p0=True, t2=1.0, clean=True):
    if not p0:
        return {"board": b, "P0_ok": False, "P0_reasons": ["no fit"], "scorer": "p1", "evaluator": "e7",
                "placer": {"status": "no fit: rows do not fit", "wall_s": 0.1}, "router": None,
                "tiers": {"T0_integrity_ok": False, "T1_shorts": None, "T2_legal_completion": 0.0,
                          "T3_drc_errors": None, "clean_pass": False, "flags": [], "detail": {}}}
    return {"board": b, "P0_ok": True, "P0_reasons": [], "scorer": "p1", "evaluator": "e7",
            "placer": {"status": "ok", "wall_s": 0.2}, "router": {"status": "ok", "wall_s": 30.0},
            "tiers": {"T0_integrity_ok": True, "T1_shorts": 0, "T2_legal_completion": t2, "T3_drc_errors": 0 if clean
                      else 2, "clean_pass": clean, "flags": [], "detail": {}}}


def rows():
    out = [row(b) for b in IDS]
    for i in (0, 1, 5):
        out[i] = row(IDS[i], p0=False)
    out[10] = row(IDS[10], t2=0.5, clean=False)
    return out


def loads(post=None):
    """9 waves of 5 min, one minute apart, starting 01:00; post = {wave: load1} overrides the post reading 3.0."""
    out = []
    for w in range(1, 10):
        m = (w - 1) * 6
        pre, after = f"2026-10-12 01:{m:02d}:00", f"2026-10-12 01:{m + 5:02d}:00"
        out.append({"time": pre, "step": 1, "minute": m, "run": RUN, "wave": str(w), "label": "before",
                    "loadavg": [1.0, 1.0, 1.0]})
        l1 = (post or {}).get(str(w), 3.0)
        out.append({"time": after, "step": 1, "minute": m + 5, "run": RUN, "wave": str(w), "label": "after",
                    "loadavg": [l1, 1.0, 1.0], "pre_time": pre, "tsv_samples": [], "loaded_above": 21.4,
                    "loaded": l1 > 21.4})
    return out


def tree():
    return {"waves": {str(w): {"tree_commit": "c" * 40, "status_porcelain_eval": "",
                                "same_eval_tree_as_release": True, "post_tree_clean": True} for w in range(1, 10)}}


META = {"key": {"suite": "place-v2", "manifest_sha256": SHA, "source": "grid", "scorer": "p1",
                "inner_router": {"name": "pin", "commit": "f5d8428", "budget_s": 300, "seed": 0}, "grid": {}}}
MEAN = round((31 * 1.0 + 0.5) / 35, 6)
SUMMARY = {"n": 35, "mean_T2": MEAN, "clean": 31, "P0_fails": 3}


def test_refuses_an_unfinished_run():
    assert g.finished(rows()[:34], SUMMARY, IDS)
    assert g.finished(rows(), None, IDS) == ["no summary.json"]
    assert g.finished(rows()[:34] + rows()[:1], SUMMARY, IDS)  # 35 rows, one board twice
    assert g.finished(rows(), SUMMARY, IDS) == []


def test_numbers_and_checks():
    rep = g.build(RUN, 1, rows(), SUMMARY, META, tree(), loads(), IDS, SHA)
    assert (rep["n"], rep["mean_T2"], rep["clean"], rep["P0_fails"], rep["T0_fails"]) == (35, MEAN, 31, 3, 3)
    assert rep["checks_failed"] == [] and rep["may_enter_floor_and_bar"] is True
    assert rep["wall"]["wall_min"] == 53.0 and rep["wall"]["wave_min"]["9"] == 5.0
    assert rep["wall"]["wave_min_sum"] == 45.0 and rep["wall"]["steps"] == [1]
    assert [r["board"] for r in rep["rows"]] == IDS and rep["rows"][10]["wave"] == "3"
    assert rep["rows"][0]["T2"] == 0.0 and rep["rows"][0]["clean"] is False
    assert rep["named_rows"]["no_grid_fit (placer status not ok; a result: P0 fails, T2 counts 0)"] == \
        [IDS[0], IDS[1], IDS[5]]
    assert g.markdown(rep).startswith("ONE RUN, NO FLOOR AND NO BAR YET")
    assert g.markdown(rep).count("\n| b") == 36  # the header line "| board" and 35 rows
    assert rep["rows"][10]["failed_tiers"] == [] and rep["rows"][10]["capped_types"] == []
    capped = rows()
    capped[20]["tiers"]["detail"] = {"capped_types": ["clearance"]}
    capped[20]["tiers"]["flags"] = ["T3"]
    rep2 = g.build(RUN, 1, capped, SUMMARY, META, tree(), loads(), IDS, SHA)
    assert rep2["named_rows"]["drc_report_at_cap (a DRC type at kicad-cli's report cap)"] == [IDS[20]]
    assert rep2["rows"][20]["failed_tiers"] == ["T3"]


def test_checks_can_fail():
    off = g.build(RUN, 1, rows(), {**SUMMARY, "mean_T2": MEAN + 0.01, "clean": 30}, META, tree(), loads(), IDS, SHA)
    assert off["checks_failed"] == ["mean_T2_is_summary_json", "clean_is_summary_json"]
    t = tree()
    t["waves"]["4"]["status_porcelain_eval"] = " M eval/metrics.py"
    assert g.build(RUN, 1, rows(), SUMMARY, META, t, loads(), IDS, SHA)["checks_failed"] == \
        ["tree_one_commit_clean_eval"]
    bad = rows()
    bad[7]["scorer"] = "e6-draft"
    assert "every_row_p1_e7" in g.build(RUN, 1, bad, SUMMARY, META, tree(), loads(), IDS, SHA)["checks_failed"]
    assert "meta_suite_and_sha" in g.build(RUN, 1, rows(), SUMMARY, META, tree(), loads(), IDS, "0" * 64)[
        "checks_failed"]


def test_loaded_wave_keeps_the_run_out():
    rep = g.build(RUN, 1, rows(), SUMMARY, META, tree(), loads({"6": 46.44}), IDS, SHA)
    assert rep["load"]["loaded_waves"] == ["6"] and rep["may_enter_floor_and_bar"] is False
    assert rep["load"]["loaded_boards"] == IDS[20:24] and rep["checks_failed"] == []
    assert g.build(RUN, 1, rows(), SUMMARY, META, tree(), loads({"6": 21.4}), IDS, SHA)["load"]["loaded_waves"] == []


def test_set_aside_run_is_named_from_disk(tmp_path):
    rid = next(iter(g.ASIDE))
    d = tmp_path / "runs/eval" / rid / g.SUITE
    d.mkdir(parents=True)
    (d / "rows.jsonl").write_text("{}\n{}\n{}\n{}\n")
    pre = "2026-10-12 01:10:46"
    ls = [{"time": pre, "step": 1, "run": rid, "wave": "1", "label": "before", "loadavg": [45.69, 1.0, 1.0],
           "marked": True},
          {"time": "2026-10-12 01:15:16", "step": 1, "run": rid, "wave": "1", "label": "after",
           "loadavg": [6.87, 1.0, 1.0], "pre_time": pre, "tsv_samples": [["2026-10-12T01:12:34", 43.5]],
           "loaded_above": 21.4, "loaded": True}]
    aside = g.set_aside(ls + loads(), tmp_path)
    assert aside[0]["rows"] == 4 and aside[0]["loaded_waves"] == ["1"] and aside[0]["pre_load1"] == {"1": 45.69}
    plain = g.build(RUN, 2, rows(), SUMMARY, META, tree(), loads(), IDS, SHA)
    rep = g.with_aside(plain, aside)
    assert rep["checks_failed"] == [] and list(rep)[-1] == "rows" and rep["set_aside_runs"] == aside
    assert rep["mean_T2"] == plain["mean_T2"] and rep["rows"] == plain["rows"]
    assert f"Set aside: {rid} (4 rows; LOADED waves ['1']" in g.markdown(rep) and "Set aside" not in g.markdown(plain)
    # both checks can fail: the reported run is itself set aside; a set-aside run the disk shows whole and unloaded
    assert g.with_aside(plain, [{**aside[0], "run_id": RUN}])["checks_failed"] == ["this_run_is_not_set_aside"]
    assert g.with_aside(plain, [{**aside[0], "rows": 35, "loaded_waves": []}])["checks_failed"] == \
        ["a_set_aside_run_shows_why_on_disk"]
    assert g.set_aside(loads(), tmp_path / "none")[0]["rows"] == 0


def test_a_run_set_aside_later_leaves_an_older_report_alone(tmp_path):
    late = [r for r, n in g.ASIDE_FROM.items() if n > 2]
    assert late and all(r in g.ASIDE for r in late)
    two = [a["run_id"] for a in g.set_aside(loads(), tmp_path, 2)]
    assert two == [a["run_id"] for a in g.set_aside(loads(), tmp_path)] and not set(late) & set(two)
    assert [a["run_id"] for a in g.set_aside(loads(), tmp_path, 3)] == two + late


def stopped_at_2(**kw):
    """Two waves done, a load.tsv sample of 23.59 inside wave 2 (the recorder's line says loaded)."""
    ls = [x for x in loads() if x["wave"] in ("1", "2")]
    ls[3] = {**ls[3], "tsv_samples": [["2026-10-12T01:08:00", 23.59]], "loaded": True}
    t = {"waves": {w: tree()["waves"][w] for w in ("1", "2")}}
    a = {"rows": rows()[:8], "summary_n": 8, "tree": t, "loads": ls, "sha": SHA, **kw}
    return g.stopped(RUN, 3, "grid-y", a["rows"], a["summary_n"], META, a["tree"], a["loads"], IDS, a["sha"])


def test_stopped_run_is_reported_as_not_entered():
    rep = stopped_at_2()
    assert rep["first_line"].startswith("NOT ENTERED, INFORMATIONAL") and "grid-y" in rep["first_line"]
    assert rep["checks_failed"] == [] and rep["mean_T2"] is None and "may_enter_floor_and_bar" not in rep
    assert (rep["rows_on_disk"], rep["waves_done"], rep["stopped_at_wave"]) == (8, ["1", "2"], "2")
    assert rep["load"]["loaded_waves"] == ["2"] and rep["load"]["loaded_boards"] == IDS[4:8]
    assert [r["board"] for r in rep["rows"]] == IDS[:8] and rep["next_run_id"] == "grid-y"
    md = g.markdown_stopped(rep)
    assert md.startswith("NOT ENTERED") and md.count("\n| b") == 9 and "Mean T2" not in md
    # each check can fail
    assert stopped_at_2(loads=[x for x in loads() if x["wave"] in ("1", "2")])["checks_failed"] == \
        ["a_wave_is_LOADED", "no_wave_was_routed_after_the_first_LOADED_one"]
    three = stopped_at_2()["checks_failed"]
    ls3 = [x for x in loads() if x["wave"] in ("1", "2", "3")]
    ls3[3] = {**ls3[3], "loaded": True}
    t3 = {"waves": {w: tree()["waves"][w] for w in ("1", "2", "3")}}
    assert three == [] and stopped_at_2(loads=ls3, tree=t3, rows=rows()[:12])["checks_failed"] == \
        ["no_wave_was_routed_after_the_first_LOADED_one"]
    assert stopped_at_2(rows=rows()[:7])["checks_failed"] == ["rows_are_the_done_waves_boards"]
    assert stopped_at_2(rows=rows()[:7] + rows()[9:10])["checks_failed"] == ["rows_are_the_done_waves_boards"]
    assert stopped_at_2(summary_n=35)["checks_failed"] == ["run_was_not_closed (no whole-suite summary.json)"]
    assert stopped_at_2(summary_n=None)["checks_failed"] == []
    assert stopped_at_2(sha="0" * 64)["checks_failed"] == ["meta_suite_and_sha"]
    assert stopped_at_2(tree=tree())["checks_failed"] == ["tree_record_is_the_done_waves"]


def test_sample_between_waves_goes_to_the_wave_before():
    tsv = [["2026-10-12T01:03:00", 40.0],   # inside wave 1: the recorder's business, not a gap sample
           ["2026-10-12T01:11:30", 30.0],   # between wave 2's post (01:11) and wave 3's pre (01:12)
           ["2026-10-12T01:17:30", 5.0],    # between wave 3 and 4, below the limit
           ["2026-10-12T02:30:00", 50.0]]   # after the run
    rep = g.build(RUN, 1, rows(), SUMMARY, META, tree(), loads(), IDS, SHA, tsv)
    assert rep["load"]["tsv_samples_between_waves [time, load1, wave before]"] == \
        [["2026-10-12T01:11:30", 30.0, "2"], ["2026-10-12T01:17:30", 5.0, "3"]]
    assert rep["load"]["loaded_waves"] == ["2"] and rep["may_enter_floor_and_bar"] is False


AA3B = "grid-place-v2-e7-aa3b"


def start_rule_loads(post=None):
    """loads() under the start rule's run id, with two hold readings before wave 3's start (pre 01:12:00)."""
    ls = [dict(x, run=AA3B) for x in loads(post)]
    hold = {"step": 4, "minute": 11, "run": AA3B, "wave": "3", "label": "hold"}
    return ls[:4] + [{**hold, "time": "2026-10-12 01:11:10", "loadavg": [9.0, 1.0, 1.0]},
                     {**hold, "time": "2026-10-12 01:11:40", "loadavg": [7.0, 1.0, 1.0]}] + ls[4:]


def test_wave_table_lists_every_wave_with_its_readings_and_holds():
    tab = g.wave_table(start_rule_loads(), AA3B, [["2026-10-12T01:11:30", 9.5]])
    assert [w["wave"] for w in tab] == [str(i) for i in range(1, 10)]
    assert (tab[0]["pre_time"], tab[0]["post_time"], tab[0]["pre_load1"], tab[0]["post_load1"]) == \
        ("2026-10-12 01:00:00", "2026-10-12 01:05:00", 1.0, 3.0)
    assert tab[2]["holds_before"] == [["2026-10-12 01:11:10", 9.0, "hold"], ["2026-10-12 01:11:40", 7.0, "hold"]]
    assert all(not w["holds_before"] for w in tab if w["wave"] != "3")
    assert tab[1]["tsv_gap_after"] == [["2026-10-12T01:11:30", 9.5]] and not any(w["loaded"] for w in tab)
    assert g.wave_table(start_rule_loads(), "another-run", []) == []


def test_wave_table_is_loaded_by_a_post_reading_an_inside_sample_or_a_gap_sample():
    ls = start_rule_loads({"6": 46.44, "5": 21.4})
    for x in ls:
        if x["wave"] == "8" and x["label"] == "after":
            x["tsv_samples"] = [["2026-10-12T01:45:00", 25.0]]
    tab = g.wave_table(ls, AA3B, [["2026-10-12T01:11:30", 30.0]])
    assert [w["wave"] for w in tab if w["loaded"]] == ["2", "6", "8"]


def test_start_rule_run_reports_the_wave_table_and_its_checks():
    rep = g.build(AA3B, 3, rows(), SUMMARY, META, tree(), start_rule_loads(), IDS, SHA, [])
    assert rep["checks_failed"] == [] and len(rep["load"]["waves"]) == 9 and rep["load"]["repeated_waves"] == []
    assert rep["load"]["refused_starts"] == 0 and "under 6" in rep["load"]["start_rule"]
    md = g.markdown(rep)
    assert "- Each wave" in md and "holds 2" in md and "LOADED;" not in md.split("- Each wave")[1].split("\n")[0]
    bad = g.build(AA3B, 3, rows(), SUMMARY, META, tree(), start_rule_loads({"6": 46.44}), IDS, SHA, [])
    assert bad["checks_failed"] == ["no_loaded_wave_so_no_repeat"]
    late = start_rule_loads()
    for x in late:
        if x["wave"] == "4" and x["label"] == "before":
            x["loadavg"] = [6.0, 1.0, 1.0]
    assert g.build(AA3B, 3, rows(), SUMMARY, META, tree(), late, IDS, SHA, [])["checks_failed"] == \
        ["nine_waves_each_started_under_6"]
    assert "waves" not in g.build(RUN, 1, rows(), SUMMARY, META, tree(), loads(), IDS, SHA)["load"]
