"""Report of ONE grid-packing run of place-v2 under scorer p1 beside evaluator e7 (pcb-t27j): 35 rows, the run's
mean T2 and clean count, the tree record, the load record. One run is no floor and no bar: this tool publishes
neither and touches no champions.json or baselines file.

usage: uv run python scoreboard/tools/place_v2_grid_run.py RUN_ID N [--check]
       uv run python scoreboard/tools/place_v2_grid_run.py RUN_ID N --stopped [--check]
         a run stopped at a LOADED wave (named in NEXT_ID): the report ...-run<N>-not-entered, no suite number
  RUN_ID  runs/eval/<RUN_ID>/place-v2/ (rows.jsonl, summary.json, meta.json, tree_record.json)
  N       the run's number (1..3); the report is scoreboard/reports/<date of the last wave>-place-v2-grid-run<N>
  --check build again and compare with the stored JSON; writes nothing
It refuses (exit 2, no tier read) while the run is not finished: 35 distinct rows and a whole-suite summary.json.
Exit 1 = a closing check failed (the report is still written and names it).
"""
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUITE, SUITE_FILE, REL = "place-v2", "eval/suites/place-v2.json", "9bf28c5"
BEAD = "pcb-t27j"
LOADS = "runs/referee/place-v2-grid/loads.jsonl"
FMT = "%Y-%m-%d %H:%M:%S"
FIRST = ("ONE RUN, NO FLOOR AND NO BAR YET: grid packing on place-v2 (35 boards), run {n} of the 3 that the "
         "suite's noise floor and grid bar will be made from; no verdict, nothing published, nothing promoted.")


# Runs of this bead that are set aside. From run 2's report on, each is named in the report with what the disk shows
# of it (run 1's report was written before any run was set aside and keeps its fields).
ASIDE = {"grid-place-v2-e7-aa2": "the lead's answer (b) on the bead, PLAN c20261012-012935: its wave 1 was LOADED, it "
                                 "stays at its rows, and run 2 is grid-place-v2-e7-aa2b",
         "grid-place-v2-e7-aa3": "the lead's rule 1 on the bead (PLAN c20261012-012935): its wave 2 turned LOADED, the "
                                 "run was stopped at that wave, and run 3 is taken again as grid-place-v2-e7-aa3b"}
# The first report number that names a set-aside run (2 when not listed): a run set aside later leaves an older
# report equal to its rebuild.
ASIDE_FROM = {"grid-place-v2-e7-aa3": 3}
# A run stopped at a LOADED wave (--stopped) and the id its run number is taken again under.
NEXT_ID = {"grid-place-v2-e7-aa3": "grid-place-v2-e7-aa3b"}
NOT_ENTERED = ("NOT ENTERED, INFORMATIONAL: grid packing on place-v2, run {n} under the id {rid} was STOPPED at wave {w} "
               "because that wave is LOADED (the lead's rule on the bead); {k} of {of} rows, no mean T2, in no floor "
               "and no bar, no verdict; run {n} is taken again under {nxt}.")


def set_aside(loads: list, root: Path, n: int = 2) -> list:
    """What the disk shows of each run set aside by report number n (ASIDE, ASIDE_FROM): its row count and its load
    record. Reads no tier."""
    out = []
    for rid, why in ASIDE.items():
        if ASIDE_FROM.get(rid, 2) > n:
            continue
        p = root / "runs/eval" / rid / SUITE / "rows.jsonl"
        tm = times(loads, rid)
        out.append({"run_id": rid, "status": "informational: in no floor and no bar", "why": why,
                    "rows": len([x for x in p.read_text().splitlines() if x.strip()]) if p.exists() else 0,
                    "waves": sorted(tm["wave_min"]), "loaded_above": tm["loaded_above"],
                    "loaded_waves": tm["loaded_waves"], "pre_load1": tm["pre_load1"],
                    "post_load1": tm["post_load1"], "tsv_samples": tm["tsv_samples"]})
    return out


def with_aside(rep: dict, aside: list) -> dict:
    """The report plus the set-aside runs (before the rows) and two closing checks on them."""
    checks = {**rep["checks"],
              "this_run_is_not_set_aside": rep["run_id"] not in [a["run_id"] for a in aside],
              "a_set_aside_run_shows_why_on_disk": all(a["loaded_waves"] or a["rows"] < rep["n"] for a in aside)}
    out = {k: v for k, v in rep.items() if k != "rows"}
    out.update({"set_aside_runs": aside, "checks": checks,
                "checks_failed": [k for k, v in checks.items() if not v], "rows": rep["rows"]})
    return out


def finished(rows: list, summary: dict | None, ids: list) -> list:
    """Why the run is not finished ([] = finished). Reads no tier."""
    why = []
    got = [r["board"] for r in rows]
    if sorted(got) != sorted(ids):
        why.append(f"rows {len(got)} ({len(set(got))} distinct) of {len(ids)}")
    if not summary:
        why.append("no summary.json")
    elif summary.get("n") != len(ids):
        why.append(f"summary.json n = {summary.get('n')}")
    return why


def times(loads: list, run_id: str) -> dict:
    ls = [x for x in loads if x["run"] == run_id and x["wave"] != "summary"]
    t = lambda s: time.mktime(time.strptime(s, FMT))  # noqa: E731
    per = {x["wave"]: round((t(x["time"]) - t(x["pre_time"])) / 60, 2)
           for x in ls if x["label"] == "after" and x.get("pre_time")}
    pres = [x["time"] for x in ls if x["label"] == "before"]
    posts = [x["time"] for x in ls if x["label"] == "after"]
    after = [x for x in ls if x["label"] == "after"]
    return {"first_pre": min(pres) if pres else None, "last_post": max(posts) if posts else None,
            "wall_min": round((t(max(posts)) - t(min(pres))) / 60, 1) if pres and posts else None,
            "wave_min": per, "wave_min_sum": round(sum(per.values()), 1),
            "longest_wave": max(per, key=lambda k: per[k]) if per else None,
            "steps": sorted({x["step"] for x in ls}),
            "loaded_above": after[0].get("loaded_above") if after else None,
            "loaded_waves": sorted({x["wave"] for x in after if x.get("loaded")}),
            "marked_waves": sorted({x["wave"] for x in ls if x.get("marked")}),
            "pre_load1": {x["wave"]: x["loadavg"][0] for x in ls if x["label"] == "before"},
            "post_load1": {x["wave"]: x["loadavg"][0] for x in after},
            "tsv_samples": {x["wave"]: x.get("tsv_samples") for x in after if x.get("tsv_samples")}}


def gap_samples(loads: list, run_id: str, tsv: list) -> list:
    """[time, load1, wave before] of the load.tsv samples stamped between one wave's post and the next wave's pre.
    The recorder files a sample only inside a wave; a sample seconds after a post is that wave's last minute, so
    one above the limit makes the wave before it LOADED here."""
    after = sorted((x["time"].replace(" ", "T"), x["wave"]) for x in loads
                   if x["run"] == run_id and x["label"] == "after" and x["wave"] != "summary")
    before = sorted(x["time"].replace(" ", "T") for x in loads
                    if x["run"] == run_id and x["label"] == "before" and x["wave"] != "summary")
    out = []
    for stamp, load1 in tsv:
        prev = [a for a in after if a[0] < stamp]
        nxt = [b for b in before if b > stamp]
        if prev and nxt and not any(prev[-1][0] < b < stamp for b in before):
            out.append([stamp, load1, prev[-1][1]])
    return out


START_RULE = {"grid-place-v2-e7-aa3b": (
    "PLAN c20261012-034952 (the bead's note, fixed before this run's data; it replaces 'a LOADED wave stops the "
    "run'): (1) a wave starts only at a 1-minute load under 6 with nothing of the run running (readings about every "
    "2 min; 10 min without one is a refused start; 3 refused starts in a row end the step); (2) a LOADED wave does "
    "not stop the run: its rows are set aside unread and the wave is routed again once after wave 9; (3) the run "
    "is not whole if a repeat is LOADED again or more than 3 of the 9 waves were LOADED; LOADED keeps its "
    "definition and its limit")}


def wave_table(loads: list, run_id: str, tsv: list) -> list:
    """Rule 4 of PLAN c20261012-034952: one entry per wave from the load records only (no row is read): its time
    window, the readings before and after, the hold readings before its start, the load-file samples inside it
    and in the gap after it, and LOADED yes or no by build()'s definition (the post reading, a sample inside, or a
    sample in the gap after it above the limit)."""
    ls = [x for x in loads if x["run"] == run_id and x["wave"] != "summary"]
    gaps = gap_samples(loads, run_id, tsv)
    pre = {(x["wave"], x["time"]): x["loadavg"][0] for x in ls if x["label"] == "before"}
    out = []
    for a in [x for x in ls if x["label"] == "after"]:
        w, inside = a["wave"], a.get("tsv_samples") or []
        gap = [[s, v] for s, v, gw in gaps if gw == w]
        out.append({"wave": w, "pre_time": a["pre_time"], "post_time": a["time"],
                    "pre_load1": pre[(w, a["pre_time"])],
                    "post_load1": a["loadavg"][0],
                    "holds_before": [[x["time"], x["loadavg"][0], x["label"]] for x in ls
                                     if x["wave"] == w and x["label"] in ("hold", "refused")
                                     and x["time"] <= a["pre_time"]],
                    "tsv_inside": inside, "tsv_gap_after": gap,
                    "loaded": max([v for _, v in inside + gap] + [a["loadavg"][0]]) > a["loaded_above"]})
    return out


def read_tsv(path: Path) -> list:
    out = []
    for ln in path.read_text().splitlines() if path.exists() else []:
        p = ln.split("\t")
        if len(p) > 1 and not ln.startswith("#"):
            out.append([p[0], float(p[1])])
    return out


def one_row(b: str, r: dict, wave: str, loaded: bool) -> dict:
    x = r.get("tiers") or {}
    pl, ro = r.get("placer") or {}, r.get("router") or {}
    return {
        "board": b, "wave": wave, "P0": bool(r.get("P0_ok")),
        "P0_reasons": r.get("P0_reasons") or [], "T0": x.get("T0_integrity_ok") is True,
        "T1": x.get("T1_shorts"), "T2": x.get("T2_legal_completion") or 0.0, "T3": x.get("T3_drc_errors"),
        "clean": bool(r.get("P0_ok") and x.get("clean_pass")),
        "seconds": round((pl.get("wall_s") or 0) + (ro.get("wall_s") or 0), 1),
        "placer_status": pl.get("status"), "router_status": ro.get("status"), "router_rc": ro.get("rc"),
        "failed_tiers": x.get("flags") or [], "capped_types": (x.get("detail") or {}).get("capped_types") or [],
        "evaluator_error": (x.get("detail") or {}).get("error"),
        "scorer_error": r.get("scorer_error"), "scorer": r.get("scorer"), "evaluator": r.get("evaluator"),
        "loaded_wave": loaded}


def stopped(run_id: str, n: int, nxt: str, rows: list, summary_n: int | None, meta: dict, tree: dict, loads: list,
            ids: list, suite_sha: str, tsv: list | None = None, readings: dict | None = None) -> dict:
    """The report of a run that was stopped at a LOADED wave: what the disk holds of it, why it was stopped, and no
    suite number (a mean over part of the boards is none). Its rows read informational."""
    wave_of = {b: str(i // 4 + 1) for i, b in enumerate(ids)}
    tm = times(loads, run_id)
    gaps = gap_samples(loads, run_id, tsv or [])
    if tm["loaded_above"] is not None:
        tm["loaded_waves"] = sorted(set(tm["loaded_waves"]) | {w for _, v, w in gaps if v > tm["loaded_above"]})
    done = sorted(tm["wave_min"], key=int)
    loaded = sorted(tm["loaded_waves"], key=int)
    by = {r["board"]: r for r in rows}
    want = [b for b in ids if wave_of[b] in done]
    out_rows = [one_row(b, by[b], wave_of[b], wave_of[b] in loaded) for b in ids if b in by]
    key = meta.get("key", {})
    waves = {k: v for k, v in (tree.get("waves") or {}).items() if k != "summary"}
    commits = sorted({v.get("tree_commit") for v in waves.values()})
    checks = {
        "a_wave_is_LOADED": bool(loaded),
        "no_wave_was_routed_after_the_first_LOADED_one": bool(loaded) and done[-1:] == loaded[:1],
        "rows_are_the_done_waves_boards": [r["board"] for r in out_rows] == want and len(rows) == len(want),
        "run_was_not_closed (no whole-suite summary.json)": summary_n != len(ids),
        "every_row_p1_e7": all(r["scorer"] == "p1" and r["evaluator"] == "e7" for r in out_rows),
        "meta_suite_and_sha": key.get("suite") == SUITE and key.get("manifest_sha256") == suite_sha,
        "tree_record_is_the_done_waves": sorted(waves, key=int) == done,
        "tree_one_commit_clean_eval": len(commits) == 1 and all(
            v.get("status_porcelain_eval") == "" and v.get("same_eval_tree_as_release") is True
            and v.get("post_tree_clean") is True for v in waves.values()),
    }
    at = done[-1] if done else None
    return {
        "first_line": NOT_ENTERED.format(n=n, rid=run_id, w=at, k=len(rows), of=len(ids), nxt=nxt), "bead": BEAD,
        "run_id": run_id, "run_number": n, "status": "not entered: informational, in no floor and no bar",
        "next_run_id": nxt, "suite": SUITE, "suite_sha256": suite_sha, "suite_release_commit": REL,
        "evaluator": "e7", "scorer": "p1", "source": "grid", "inner_router": key.get("inner_router"),
        "tree": {"commit": commits, "record": f"runs/eval/{run_id}/{SUITE}/tree_record.json"},
        "rows_on_disk": len(rows), "of": len(ids), "waves_done": done, "stopped_at_wave": at,
        "mean_T2": None, "mean_T2_note": f"none: {len(rows)} of {len(ids)} boards are no suite number",
        "wall": {k: tm[k] for k in ("first_pre", "last_post", "wall_min", "wave_min", "wave_min_sum", "steps")},
        "load": {"rule": f"a wave is LOADED when a runs/state/load.tsv sample between its pre and post stamps or "
                         f"its post reading shows a 1-minute load above {tm['loaded_above']}; a LOADED wave stops "
                         "the run at that wave (the lead's rule 1, PLAN c20261012-012935)",
                 "loaded_waves": loaded, "loaded_boards": [r["board"] for r in out_rows if r["loaded_wave"]],
                 "marked_waves": tm["marked_waves"], "pre_load1": tm["pre_load1"], "post_load1": tm["post_load1"],
                 "tsv_samples": tm["tsv_samples"],
                 "tsv_samples_between_waves [time, load1, wave before]": gaps},
        "readings_outside_the_recorder": readings,
        "checks": checks, "checks_failed": [k for k, v in checks.items() if not v], "rows": out_rows}


def markdown_stopped(rep: dict) -> str:
    L = [rep["first_line"], "",
         f"# place-v2 grid run {rep['run_number']}, not entered ({rep['run_id']})", "",
         f"- Evaluator {rep['evaluator']}, scorer {rep['scorer']}; suite {rep['suite']} "
         f"(sha256 {rep['suite_sha256'][:8]}, release commit {rep['suite_release_commit']}); source grid packing; "
         f"tree commit {', '.join(c[:7] for c in rep['tree']['commit'])}.",
         f"- On disk: {rep['rows_on_disk']} of {rep['of']} rows, waves {rep['waves_done']}; stopped at wave "
         f"{rep['stopped_at_wave']}; LOADED waves {rep['load']['loaded_waves']}; load.tsv samples inside a wave "
         f"{rep['load']['tsv_samples']}.",
         f"- 1-minute load before each wave {rep['load']['pre_load1']}, after {rep['load']['post_load1']}. "
         f"{rep['load']['rule']}.",
         f"- Waves took {rep['wall']['wave_min']} min ({rep['wall']['first_pre']} to {rep['wall']['last_post']}).",
         f"- No mean T2 ({rep['mean_T2_note']}). Run {rep['run_number']} is taken again under {rep['next_run_id']}.",
         f"- Closing checks failed: {rep['checks_failed'] or 'none'} ({len(rep['checks'])} checks)."]
    rd = rep.get("readings_outside_the_recorder") or {}
    if rd.get("summary"):
        L.append(f"- Load readings outside the recorder: {rd['summary']}")
    L += ["", "Rows (informational):", "", "| board | wave | P0 | T0 | T1 | T2 | T3 | clean | seconds |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in rep["rows"]:
        L.append(f"| {r['board']} | {r['wave']} | {'ok' if r['P0'] else 'FAIL'} | {'ok' if r['T0'] else 'FAIL'} | "
                 f"{'-' if r['T1'] is None else r['T1']} | {r['T2']} | {'-' if r['T3'] is None else r['T3']} | "
                 f"{'yes' if r['clean'] else 'no'} | {r['seconds']} |")
    return "\n".join(L) + "\n"


def main_stopped(run_id: str, n: int, check: bool) -> int:
    run = ROOT / "runs/eval" / run_id / SUITE
    man = (ROOT / SUITE_FILE).read_bytes()
    ids = json.loads(man)["ids"]
    rows = [json.loads(x) for x in (run / "rows.jsonl").read_text().splitlines() if x.strip()]
    loads = [json.loads(x) for x in (ROOT / LOADS).read_text().splitlines() if x.strip()]
    if run_id not in NEXT_ID or {r["board"] for r in rows} == set(ids):
        print(json.dumps({"refused": "--stopped is for a run named in NEXT_ID that does not hold every board"}))
        return 2
    rd = ROOT / "runs/referee/place-v2-grid" / f"{run_id}.readings.json"
    sp = run / "summary.json"
    rep = stopped(run_id, n, NEXT_ID[run_id], rows, json.loads(sp.read_text()).get("n") if sp.exists() else None,
                  json.loads((run / "meta.json").read_text()), json.loads((run / "tree_record.json").read_text()),
                  loads, ids, hashlib.sha256(man).hexdigest(), read_tsv(ROOT / "runs/state/load.tsv"),
                  json.loads(rd.read_text()) if rd.exists() else None)
    base = ROOT / "scoreboard/reports" / f"{rep['wall']['last_post'][:10]}-place-v2-grid-run{n}-not-entered"
    text = json.dumps(rep, indent=1) + "\n"
    if check:
        same = base.with_suffix(".json").exists() and base.with_suffix(".json").read_text() == text
    else:
        base.with_suffix(".json").write_text(text)
        base.with_suffix(".md").write_text(markdown_stopped(rep))
        same = True
    print(json.dumps({"report": str(base.relative_to(ROOT)) + ".json", "check_same": same,
                      "rows_on_disk": rep["rows_on_disk"], "waves_done": rep["waves_done"],
                      "stopped_at_wave": rep["stopped_at_wave"], "loaded_waves": rep["load"]["loaded_waves"],
                      "wave_min": rep["wall"]["wave_min"], "checks_failed": rep["checks_failed"],
                      "n_checks": len(rep["checks"])}))
    return 0 if same and not rep["checks_failed"] else 1


def build(run_id: str, n: int, rows: list, summary: dict, meta: dict, tree: dict, loads: list, ids: list,
          suite_sha: str, tsv: list | None = None) -> dict:
    by = {r["board"]: r for r in rows}
    wave_of = {b: str(i // 4 + 1) for i, b in enumerate(ids)}
    tm = times(loads, run_id)
    gaps = gap_samples(loads, run_id, tsv or [])
    tm["gap_samples"] = gaps
    if tm["loaded_above"] is not None:
        tm["loaded_waves"] = sorted(set(tm["loaded_waves"]) | {w for _, v, w in gaps if v > tm["loaded_above"]})
    out_rows = [one_row(b, by[b], wave_of[b], wave_of[b] in tm["loaded_waves"]) for b in ids]
    mean = round(sum(r["T2"] for r in out_rows) / len(out_rows), 6)
    clean = sum(r["clean"] for r in out_rows)
    key = meta.get("key", {})
    waves = {k: v for k, v in (tree.get("waves") or {}).items() if k != "summary"}
    commits = sorted({v.get("tree_commit") for v in waves.values()})
    named = {
        "no_grid_fit (placer status not ok; a result: P0 fails, T2 counts 0)":
            [r["board"] for r in out_rows if r["placer_status"] != "ok"],
        "router_status_not_ok": [r["board"] for r in out_rows if r["P0"] and r["router_status"] != "ok"],
        "router_rc_not_0": [r["board"] for r in out_rows if r["router_rc"] not in (None, 0)],
        "censored (time cap)": [r["board"] for r in out_rows if r["router_status"] == "timeout"],
        "scorer_error": [r["board"] for r in out_rows if r["scorer_error"]],
        "evaluator_error": [r["board"] for r in out_rows if r["evaluator_error"]],
        "drc_report_at_cap (a DRC type at kicad-cli's report cap)": [r["board"] for r in out_rows
                                                                      if r["capped_types"]]}
    checks = {
        "rows_35_in_suite_order": [r["board"] for r in out_rows] == ids and len(ids) == 35,
        "mean_T2_is_summary_json": mean == summary.get("mean_T2"),
        "clean_is_summary_json": clean == summary.get("clean"),
        "P0_fails_is_summary_json": sum(not r["P0"] for r in out_rows) == summary.get("P0_fails"),
        "every_row_p1_e7": all(r["scorer"] == "p1" and r["evaluator"] == "e7" for r in out_rows),
        "meta_suite_and_sha": key.get("suite") == SUITE and key.get("manifest_sha256") == suite_sha,
        "meta_source_grid": key.get("source") == "grid" and key.get("scorer") == "p1",
        "tree_record_9_waves": sorted(waves) == [str(i) for i in range(1, 10)],
        "tree_one_commit_clean_eval": len(commits) == 1 and all(
            v.get("status_porcelain_eval") == "" and v.get("same_eval_tree_as_release") is True
            and v.get("post_tree_clean") is True for v in waves.values()),
        "load_record_9_waves": sorted(tm["wave_min"]) == [str(i) for i in range(1, 10)],
        "a_P0_fail_row_has_T2_0": all(r["T2"] == 0.0 and not r["clean"] for r in out_rows if not r["P0"]),
    }
    loaded = tm["loaded_waves"]
    extra = {}
    if run_id in START_RULE:  # rule 4: every wave with its readings; this report is for a run with no LOADED wave
        tab = wave_table(loads, run_id, tsv or [])
        checks["wave_table_names_the_loaded_waves"] = sorted(w["wave"] for w in tab if w["loaded"]) == loaded
        checks["nine_waves_each_started_under_6"] = len(tab) == 9 and all(w["pre_load1"] < 6 for w in tab)
        checks["no_loaded_wave_so_no_repeat"] = not loaded
        extra = {"start_rule": START_RULE[run_id], "waves": tab, "repeated_waves": [],
                 "refused_starts": sum(x[2] == "refused" for w in tab for x in w["holds_before"])}
    return {
        "first_line": FIRST.format(n=n), "bead": BEAD, "run_id": run_id, "run_number": n, "suite": SUITE,
        "suite_sha256": suite_sha, "suite_release_commit": REL, "evaluator": "e7", "scorer": "p1",
        "source": "grid", "grid": key.get("grid"), "inner_router": key.get("inner_router"),
        "tree": {"commit": commits, "status_porcelain_eval": sorted({v.get("status_porcelain_eval") for v in
                                                                      waves.values()}, key=str),
                 "eval_equals_release_commit": all(v.get("same_eval_tree_as_release") is True
                                                   for v in waves.values()) and bool(waves),
                 "record": f"runs/eval/{run_id}/{SUITE}/tree_record.json"},
        "n": len(out_rows), "mean_T2": mean, "clean": clean,
        "P0_fails": sum(not r["P0"] for r in out_rows), "T0_fails": sum(not r["T0"] for r in out_rows),
        "T1_above_0": sum((r["T1"] or 0) > 0 for r in out_rows),
        "mean_T2_note": "over all 35 boards; a board with no grid fit fails P0 and counts T2 0 (eval.place_suite's "
                        "summarize)",
        "wall": {**{k: tm[k] for k in ("first_pre", "last_post", "wall_min", "wave_min", "wave_min_sum",
                                       "longest_wave", "steps")},
                 "note": "wall_min = first pre to last post; for a run split over steps read wave_min_sum"},
        "load": {"rule": f"a wave is LOADED when a runs/state/load.tsv sample between its pre and post stamps or "
                         f"its post reading shows a 1-minute load above {tm['loaded_above']} (the task's 20, raised "
                         "to place-v1's largest stored grid post reading 16.4 plus 5); a 1-minute load above 6 "
                         "before a wave marks it",
                 "loaded_waves": loaded, "loaded_boards": [r["board"] for r in out_rows if r["loaded_wave"]],
                 "marked_waves": tm["marked_waves"], "pre_load1": tm["pre_load1"], "post_load1": tm["post_load1"],
                 "tsv_samples": tm["tsv_samples"],
                 "tsv_samples_between_waves [time, load1, wave before]": tm["gap_samples"], **extra},
        "may_enter_floor_and_bar": not loaded,
        "may_enter_note": "a run with a LOADED wave stays informational and does not enter the floor or the bar; "
                          "whether this run enters is the publish step's reading, not this report's",
        "named_rows": named, "checks": checks, "checks_failed": [k for k, v in checks.items() if not v],
        "rows": out_rows}


def markdown(rep: dict) -> str:
    L = [rep["first_line"], "",
         f"# place-v2 grid run {rep['run_number']} ({rep['run_id']})", "",
         f"- Evaluator {rep['evaluator']}, scorer {rep['scorer']}; suite {rep['suite']} "
         f"(sha256 {rep['suite_sha256'][:8]}, release commit {rep['suite_release_commit']}); source grid packing.",
         f"- Tree: commit {', '.join(c[:7] for c in rep['tree']['commit'])}; `git status --porcelain -- eval` "
         f"empty: {rep['tree']['status_porcelain_eval'] == ['']}; eval/ equals the release commit's: "
         f"{rep['tree']['eval_equals_release_commit']}.",
         f"- Inner router pin: {rep['inner_router'].get('name')} at {rep['inner_router'].get('commit')} "
         f"(budget {rep['inner_router'].get('budget_s')} s, seed {rep['inner_router'].get('seed')}).",
         f"- Mean T2 {rep['mean_T2']} over {rep['n']} boards; clean {rep['clean']} of {rep['n']}; P0 fails "
         f"{rep['P0_fails']}; T0 fails {rep['T0_fails']}; boards with shorts {rep['T1_above_0']}.",
         f"- Wall: {rep['wall']['wall_min']} min from the first pre ({rep['wall']['first_pre']}) to the last post "
         f"({rep['wall']['last_post']}); longest wave {rep['wall']['longest_wave']} "
         f"({rep['wall']['wave_min'].get(rep['wall']['longest_wave'])} min).",
         f"- LOADED waves: {rep['load']['loaded_waves'] or 'none'}; marked before the wave: "
         f"{rep['load']['marked_waves'] or 'none'}. {rep['load']['rule']}.",
         f"- Closing checks failed: {rep['checks_failed'] or 'none'} ({len(rep['checks'])} checks)."]
    if rep["load"].get("waves"):
        L.append(f"- Start rule: {rep['load']['start_rule']}. Refused starts: {rep['load']['refused_starts']}; "
                 f"repeated waves: {rep['load']['repeated_waves'] or 'none'}.")
        L.append("- Each wave (start to end; 1-minute load before and after; hold readings before the start; "
                 "load-file samples inside it and in the gap after it; LOADED): " + "; ".join(
                     f"{w['wave']}: {w['pre_time'][11:]} to {w['post_time'][11:]}, {w['pre_load1']} and "
                     f"{w['post_load1']}, holds {len(w['holds_before'])}, samples "
                     f"{[v for _, v in w['tsv_inside'] + w['tsv_gap_after']] or 'none'}, "
                     f"{'LOADED' if w['loaded'] else 'no'}" for w in rep["load"]["waves"]) + ".")
    for k, v in rep["named_rows"].items():
        L.append(f"- {k}: {len(v)}" + (": " + ", ".join(v) if v else ""))
    for a in rep.get("set_aside_runs") or []:
        L.append(f"- Set aside: {a['run_id']} ({a['rows']} rows; LOADED waves {a['loaded_waves'] or 'none'}; load "
                 f"before each wave {a['pre_load1']}): {a['status']}. Why: {a['why']}.")
    L += ["", "| board | wave | P0 | T0 | T1 | T2 | T3 | clean | seconds |", "|---|---|---|---|---|---|---|---|---|"]
    for r in rep["rows"]:
        L.append(f"| {r['board']} | {r['wave']} | {'ok' if r['P0'] else 'FAIL'} | {'ok' if r['T0'] else 'FAIL'} | "
                 f"{'-' if r['T1'] is None else r['T1']} | {r['T2']} | {'-' if r['T3'] is None else r['T3']} | "
                 f"{'yes' if r['clean'] else 'no'} | {r['seconds']} |")
    return "\n".join(L) + "\n"


def main(argv: list) -> int:
    run_id, n, check = argv[0], int(argv[1]), "--check" in argv
    if "--stopped" in argv:
        return main_stopped(run_id, n, check)
    if "--waves" in argv:  # load records only, no row read: which waves are LOADED (rule 2's choice)
        tab = wave_table([json.loads(x) for x in (ROOT / LOADS).read_text().splitlines() if x.strip()], run_id,
                         read_tsv(ROOT / "runs/state/load.tsv"))
        print(json.dumps({"run": run_id, "waves_done": [w["wave"] for w in tab],
                          "loaded": [w["wave"] for w in tab if w["loaded"]],
                          "holds": {w["wave"]: len(w["holds_before"]) for w in tab if w["holds_before"]},
                          "pre_load1_max": max([w["pre_load1"] for w in tab], default=None),
                          "post_load1_max": max([w["post_load1"] for w in tab], default=None),
                          "tsv_max": max([v for w in tab for _, v in w["tsv_inside"] + w["tsv_gap_after"]],
                                         default=None)}))
        return 0
    if run_id in START_RULE:  # rule 2: a LOADED wave's rows stay unread; such a run needs its repeats composed
        bad = [w["wave"] for w in wave_table([json.loads(x) for x in (ROOT / LOADS).read_text().splitlines()
                                              if x.strip()], run_id, read_tsv(ROOT / "runs/state/load.tsv"))
               if w["loaded"]]
        if bad:
            print(json.dumps({"refused": "LOADED waves: route them again and compose; no row read", "waves": bad}))
            return 2
    run = ROOT / "runs/eval" / run_id / SUITE
    man = (ROOT / SUITE_FILE).read_bytes()
    ids = json.loads(man)["ids"]
    rows = [json.loads(x) for x in (run / "rows.jsonl").read_text().splitlines() if x.strip()]
    sp = run / "summary.json"
    summary = json.loads(sp.read_text()) if sp.exists() else None
    why = finished(rows, summary, ids)
    if why:
        print(json.dumps({"refused": "run not finished", "why": why}))
        return 2
    loads = [json.loads(x) for x in (ROOT / LOADS).read_text().splitlines() if x.strip()]
    rep = build(run_id, n, rows, summary, json.loads((run / "meta.json").read_text()),
                json.loads((run / "tree_record.json").read_text()), loads, ids, hashlib.sha256(man).hexdigest(),
                read_tsv(ROOT / "runs/state/load.tsv"))
    if n >= 2:
        rep = with_aside(rep, set_aside(loads, ROOT, n))
    base =ROOT / "scoreboard/reports" / f"{rep['wall']['last_post'][:10]}-place-v2-grid-run{n}"
    text = json.dumps(rep, indent=1) + "\n"
    if check:
        same = base.with_suffix(".json").exists() and base.with_suffix(".json").read_text() == text
    else:
        base.with_suffix(".json").write_text(text)
        base.with_suffix(".md").write_text(markdown(rep))
        same = True
    print(json.dumps({"report": str(base.relative_to(ROOT)) + ".json", "check_same": same, "n": rep["n"],
                      "mean_T2": rep["mean_T2"], "clean": rep["clean"], "P0_fails": rep["P0_fails"],
                      "T0_fails": rep["T0_fails"], "wall_min": rep["wall"]["wall_min"],
                      "longest_wave": [rep["wall"]["longest_wave"],
                                       rep["wall"]["wave_min"].get(rep["wall"]["longest_wave"])],
                      "loaded_waves": rep["load"]["loaded_waves"], "marked_waves": rep["load"]["marked_waves"],
                      "checks_failed": rep["checks_failed"],
                      "named": {k.split(" ")[0]: len(v) for k, v in rep["named_rows"].items()}}))
    return 0 if same and not rep["checks_failed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
