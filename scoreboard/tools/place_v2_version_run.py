"""Run report of a placement version on place-v2 under e7 / p1: ONE RUN, no comparison with any bar (pcb-jy5i).

usage: uv run python scoreboard/tools/place_v2_version_run.py N [--check]
N = the run number in CFG["runs"]. Writes scoreboard/reports/<date>-<version>-place-v2-e7-run<N>.json and .md.
--check rebuilds the report from the stored files and compares it with the stored JSON; it writes nothing.

Reads: runs/eval/<run>/place-v2/ (rows.jsonl, summary.json, meta.json, tree_record.json, the boards' E0 files),
the recorder's loads.jsonl and runs/state/load.tsv. Row fields are read by place_v2_grid_run.one_row (unchanged).
LOADED (the bead's item 2): a 1-minute load above 20 in a wave's post reading, in a load.tsv sample between its pre
and post stamps, or in a sample within 60 s after its post stamp; a later sample counts for no wave.
"""
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import place_v2_grid_run as G  # noqa: E402

SUITE, REL, FMT = "place-v2", "9bf28c5", "%Y-%m-%d %H:%M:%S"
CFG = {"version": "placement-v4", "commit": "c28ee7c", "bead": "pcb-jy5i", "rec": "runs/referee/placement-v4-place-v2",
       "wave_size": 3, "start_below": 6.0, "loaded_above": 20.0, "gap_s": 60,
       "runs": {1: ("placement-v4-place-v2-e7-r1", "2026-10-12"),
                2: ("placement-v4-place-v2-e7-r2", "2026-10-12"),
                3: ("placement-v4-place-v2-e7-r3", "2026-10-12")},
       # run number -> the run whose placed boards it must equal (the ruling below); runs 1 and 2 have none
       "placed_ref": {3: 1}}
PLACED_RULE = ("Referee's ruling of pcb-jy5i step 3 (bd note 2026-10-12 10:13, before wave 1): a run from a main tree "
               "whose router/ differs from run 1's tree (placement-v6's default-off switch, 38c2535) counts when the "
               "placer's archive tree equals c28ee7c blob for blob (the recorder's check) and the sha256 of every "
               "placed board equals the reference run's; no module under eval/ imports router/, the placer and the "
               "inner router run from git archives")
FIRST = ("ONE RUN, NO VERDICT: {v} ({c}) on place-v2 (35 boards), run {n} of the 3 its line_gain verdict needs "
         "(evaluator e7, scorer p1, pin fr-keepout v21 f5d8428, 300 s, seed 0). No number here is compared with the "
         "grid bar: the verdict's rules are written first, in the bead's step 4.")


def sec(s: str) -> float:
    return time.mktime(time.strptime(s.replace("T", " "), FMT))


def read_tsv(path: Path) -> list:
    out = []
    for ln in path.read_text().splitlines() if path.exists() else []:
        p = ln.split("\t")
        if len(p) > 1 and not ln.startswith("#"):
            try:
                out.append([p[0], float(p[1])])
            except ValueError:
                pass
    return out


def wave_table(loads: list, run_id: str, tsv: list, loaded_above: float, gap_s: float) -> list:
    """One entry per finished wave, from load records only (no row is read)."""
    out, holds = [], {}
    for x in loads:
        if x.get("run") != run_id or x.get("wave") == "summary":
            continue
        if x["label"] in ("hold", "refused"):
            holds[x["wave"]] = holds.get(x["wave"], 0) + 1
        if x["label"] == "after" and x.get("pre_time"):
            a, b = sec(x["pre_time"]), sec(x["time"])
            inside = [[t, v] for t, v in tsv if a <= sec(t) <= b]
            after = [[t, v] for t, v in tsv if b < sec(t) <= b + gap_s]
            out.append({"wave": x["wave"], "pre_time": x["pre_time"], "post_time": x["time"],
                        "minutes": round((b - a) / 60, 2), "pre_load1": x["pre_load1"], "post_load1": x["loadavg"][0],
                        "samples_inside": inside, "samples_within_gap_after": after,
                        "holds_before": holds.get(x["wave"], 0),
                        "loaded": max([v for _, v in inside + after] + [x["loadavg"][0]]) > loaded_above})
    return out


def build(run_id: str, n: int, rows: list, summary: dict, meta: dict, tree: dict, loads: list, ids: list,
          suite_sha: str, tsv: list, e0_missing: dict, cfg: dict = CFG, placed_ref: dict | None = None) -> dict:
    """placed_ref = {"run_id": ..., "placed": {board: sha256}} only for a run under PLACED_RULE."""
    by = {r["board"]: r for r in rows}
    k = cfg["wave_size"]
    n_waves = (len(ids) + k - 1) // k
    names = [str(i) for i in range(1, n_waves + 1)]
    wave_of = {b: str(i // k + 1) for i, b in enumerate(ids)}
    tab = wave_table(loads, run_id, tsv, cfg["loaded_above"], cfg["gap_s"])
    loaded = sorted(w["wave"] for w in tab if w["loaded"])
    out_rows = []
    for b in ids:
        if b in by:
            r = by[b]
            out_rows.append({**G.one_row(b, r, wave_of[b], wave_of[b] in loaded),
                             "placer_s": round((r.get("placer") or {}).get("wall_s") or 0, 1),
                             "router_s": round((r.get("router") or {}).get("wall_s") or 0, 1)})
    mean = round(sum(r["T2"] for r in out_rows) / len(out_rows), 6) if out_rows else None
    clean = sum(r["clean"] for r in out_rows)
    key = meta.get("key", {})
    waves = {w: v for w, v in (tree.get("waves") or {}).items() if w != "summary"}
    commits = sorted({str(v.get("tree_commit")) for v in waves.values()})
    slow = max(out_rows, key=lambda r: r["router_s"]) if out_rows else {}
    slow_p = max(out_rows, key=lambda r: r["placer_s"]) if out_rows else {}
    named = {
        "board_not_found (no row)": [b for b in ids if b not in by],
        "placer_status_not_ok": [r["board"] for r in out_rows if r["placer_status"] != "ok"],
        "P0_fail [board, reasons]": [[r["board"], r["P0_reasons"]] for r in out_rows if not r["P0"]],
        "T0_fail": [r["board"] for r in out_rows if not r["T0"]],
        "router_status_not_ok": [r["board"] for r in out_rows if r["P0"] and r["router_status"] != "ok"],
        "censored (the router hit its time cap)": [r["board"] for r in out_rows if r["router_status"] == "timeout"],
        "scorer_error": [r["board"] for r in out_rows if r["scorer_error"]],
        "evaluator_error": [r["board"] for r in out_rows if r["evaluator_error"]],
        "drc_report_at_cap (a DRC type at kicad-cli's report cap)": [r["board"] for r in out_rows
                                                                      if r["capped_types"]]}
    stop_rows = sorted(set(named["board_not_found (no row)"] + named["censored (the router hit its time cap)"]
                           + named["scorer_error"] + named["evaluator_error"] + named["router_status_not_ok"]))
    checks = {
        "rows_35_in_suite_order": [r["board"] for r in out_rows] == ids and len(ids) == 35,
        "closing_call_scored_0_of_35": summary.get("n") == 35 and summary.get("scored_now") == 0,
        "mean_T2_is_summary_json": mean == summary.get("mean_T2"),
        "clean_is_summary_json": clean == summary.get("clean"),
        "P0_fails_is_summary_json": sum(not r["P0"] for r in out_rows) == summary.get("P0_fails"),
        "every_row_p1_e7": all(r["scorer"] == "p1" and r["evaluator"] == "e7" for r in out_rows),
        "meta_suite_and_sha": key.get("suite") == SUITE and key.get("manifest_sha256") == suite_sha,
        "meta_placer_commit_and_scorer": key.get("source") == "placer" and key.get("scorer") == "p1"
        and str(key.get("commit", "")).startswith(cfg["commit"]),
        "tree_record_every_wave": sorted(waves, key=int) == names,
        "tree_one_commit_clean_eval": len(commits) == 1 and all(
            v.get("status_porcelain_eval") == "" and v.get("post_tree_clean") is True
            # since release h2 (pcb-47ma): a wave whose tree passes place_v2_tree_rule.RULE counts as well
            and (v.get("same_eval_tree_as_release") is True or v.get("tree_rule_ok") is True)
            for v in waves.values()),
        "load_record_every_wave": [w["wave"] for w in tab] == names,
        "every_wave_started_under_the_limit": bool(tab) and all(w["pre_load1"] < cfg["start_below"] for w in tab),
        "no_loaded_wave": not loaded,
        "no_censored_error_or_missing_row": not stop_rows,
        "e0_files_kept_for_every_board": not e0_missing and len(out_rows) == len(ids),
        "a_P0_fail_row_has_T2_0": all(r["T2"] == 0.0 and not r["clean"] for r in out_rows if not r["P0"]),
    }
    differ: list = []
    if placed_ref is not None:  # written only for a run under PLACED_RULE, so earlier runs' reports regenerate unchanged
        mine = {b: (by.get(b, {}).get("sha256") or {}).get("placed") for b in ids}
        differ = [b for b in ids if not mine[b] or mine[b] != placed_ref["placed"].get(b)]
        checks["placed_boards_equal_the_reference_run"] = not differ
    failed = [c for c, v in checks.items() if not v]
    return {
        "first_line": FIRST.format(v=cfg["version"], c=cfg["commit"], n=n), "bead": cfg["bead"], "run_id": run_id,
        "run_number": n, "version": cfg["version"], "placer_commit": cfg["commit"], "placer_cmd": key.get("cmd"),
        "placer_cap_s": key.get("placer_cap_s"), "suite": SUITE, "suite_sha256": suite_sha,
        "suite_release_commit": REL, "evaluator": "e7", "scorer": "p1", "source": "placer",
        "inner_router": key.get("inner_router"),
        "tree": {"commit": commits, "eval_equals_release_commit": bool(waves) and all(
            v.get("same_eval_tree_as_release") is True for v in waves.values()),
            # written only for a run recorded under the h2 tree rule, so earlier runs' reports regenerate unchanged
            **({"counts_by_tree_rule": all(v.get("tree_rule_ok") is True for v in waves.values()),
                "tree_rule": "scoreboard/tools/place_v2_tree_rule.py RULE (pcb-47ma)"}
               if any("tree_rule_ok" in v for v in waves.values()) else {}),
            **({"placed_boards": {"rule": PLACED_RULE, "reference_run": placed_ref["run_id"],
                                  "equal": len(ids) - len(differ), "of": len(ids), "differ": differ}}
               if placed_ref is not None else {}),
            "record": f"runs/eval/{run_id}/{SUITE}/tree_record.json"},
        "n": len(out_rows), "P0_pass": sum(r["P0"] for r in out_rows), "P0_fails": sum(not r["P0"] for r in out_rows),
        "T0_fails": sum(not r["T0"] for r in out_rows), "T1_above_0": sum((r["T1"] or 0) > 0 for r in out_rows),
        "mean_T2": mean, "clean": clean,
        "mean_T2_note": "over all 35 boards (a P0 failure would count T2 0); not compared with any bar here",
        "longest_router": {"board": slow.get("board"), "seconds": slow.get("router_s"), "budget_s": 300},
        "longest_placer": {"board": slow_p.get("board"), "seconds": slow_p.get("placer_s"),
                           "cap_s": key.get("placer_cap_s")},
        "wall": {"first_pre": tab[0]["pre_time"] if tab else None, "last_post": tab[-1]["post_time"] if tab else None,
                 "wall_min": round((sec(tab[-1]["post_time"]) - sec(tab[0]["pre_time"])) / 60, 1) if tab else None,
                 "wave_min_sum": round(sum(w["minutes"] for w in tab), 1),
                 "longest_wave": max(tab, key=lambda w: w["minutes"])["wave"] if tab else None},
        "load": {"rule": f"a wave starts only at a 1-minute load under {cfg['start_below']:g}; LOADED = a 1-minute "
                         f"load above {cfg['loaded_above']:g} in the post reading, in a runs/state/load.tsv sample "
                         f"inside the wave, or in a sample within {cfg['gap_s']} s after its end",
                 "wave_size": k, "waves": tab, "loaded_waves": loaded,
                 "pre_load1_range": [min(w["pre_load1"] for w in tab), max(w["pre_load1"] for w in tab)] if tab else [],
                 "post_load1_range": [min(w["post_load1"] for w in tab), max(w["post_load1"] for w in tab)]
                 if tab else [],
                 "samples": [s for w in tab for s in w["samples_inside"] + w["samples_within_gap_after"]],
                 "holds": sum(w["holds_before"] for w in tab)},
        "complete_run_for_the_verdict": not failed,
        "named_rows": named, "stop_rows": stop_rows, "e0_missing": e0_missing,
        "checks": checks, "checks_failed": failed, "rows": out_rows}


def markdown(rep: dict) -> str:
    ld, w, nm = rep["load"], rep["wall"], rep["named_rows"]
    n_cap = len(nm["drc_report_at_cap (a DRC type at kicad-cli's report cap)"])
    L = [f"# {rep['version']} on place-v2 under e7: run {rep['run_number']} ({rep['run_id']})", "",
         rep["first_line"], "",
         f"- P0 {rep['P0_pass']} of {rep['n']}; T0 failures {rep['T0_fails']}; boards with shorts {rep['T1_above_0']}; "
         f"mean T2 {rep['mean_T2']} over all {rep['n']} boards; clean {rep['clean']} of {rep['n']}.",
         f"- Censored {len(nm['censored (the router hit its time cap)'])}, router not ok "
         f"{len(nm['router_status_not_ok'])}, scorer errors {len(nm['scorer_error'])}, evaluator errors "
         f"{len(nm['evaluator_error'])}, boards not found {len(nm['board_not_found (no row)'])}; boards with a DRC "
         f"type at kicad-cli's report cap {n_cap}.",
         f"- Longest router time {rep['longest_router']['seconds']} s ({rep['longest_router']['board']}; budget 300 s); "
         f"longest placement {rep['longest_placer']['seconds']} s ({rep['longest_placer']['board']}; cap "
         f"{rep['longest_placer']['cap_s']} s).",
         f"- Wall {w['wall_min']} min ({w['first_pre']} to {w['last_post']}); {len(ld['waves'])} waves of "
         f"{ld['wave_size']} boards, the longest wave {w['longest_wave']}.",
         f"- Load: 1-minute load before the waves {ld['pre_load1_range'][0]} to {ld['pre_load1_range'][1]}, after them "
         f"{ld['post_load1_range'][0]} to {ld['post_load1_range'][1]}; load-file samples "
         f"{[s[1] for s in ld['samples']]}; holds {ld['holds']}; LOADED waves: {ld['loaded_waves'] or 'none'}.",
         f"- Rule: {ld['rule']}.",
         f"- Tree {rep['tree']['commit']}, eval/ equal to the release commit {rep['suite_release_commit']}: "
         f"{rep['tree']['eval_equals_release_commit']}; suite sha256 {rep['suite_sha256'][:8]}.",
         f"- Closing checks: {len(rep['checks'])}, failed: {rep['checks_failed'] or 'none'}. Complete run for the "
         f"verdict: {'yes' if rep['complete_run_for_the_verdict'] else 'NO'}."]
    pb = rep["tree"].get("placed_boards")
    if pb:  # a run under PLACED_RULE: say by what it counts, before the closing line
        L.insert(-1, f"- eval/ counts by the tree rule (it differs from the release commit only in eval/RELEASES and "
                     f"release h2's three files): {rep['tree'].get('counts_by_tree_rule')}. Placed boards equal to "
                     f"{pb['reference_run']}'s by sha256: {pb['equal']} of {pb['of']}"
                     f"{'' if not pb['differ'] else ' (differ: ' + ', '.join(pb['differ']) + ')'}. {pb['rule']}.")
    return "\n".join(L) + "\n"


def main(argv: list) -> int:
    n, check = int(argv[0]), "--check" in argv
    run_id, date = CFG["runs"][n]
    run = ROOT / "runs/eval" / run_id / SUITE
    man = (ROOT / "eval/suites/place-v2.json").read_bytes()
    ids = json.loads(man)["ids"]
    rows = [json.loads(x) for x in (run / "rows.jsonl").read_text().splitlines() if x.strip()]
    e0 = {}
    for r in rows:
        want = ["p0_drc.json"] + (["routed_drc.json", "router.log"] if r.get("P0_ok") else [])
        miss = [f for f in want if not (run / r["board"] / f).is_file()]
        if miss:
            e0[r["board"]] = miss
    loads = [json.loads(x) for x in (ROOT / CFG["rec"] / "loads.jsonl").read_text().splitlines() if x.strip()]
    ref, ref_n = None, CFG.get("placed_ref", {}).get(n)
    if ref_n is not None:  # the reference run's placed sha256 only; no tier of it is read here
        ref_id = CFG["runs"][ref_n][0]
        ref_rows = (ROOT / "runs/eval" / ref_id / SUITE / "rows.jsonl").read_text().splitlines()
        ref = {"run_id": ref_id, "placed": {r["board"]: (r.get("sha256") or {}).get("placed")
                                            for r in (json.loads(x) for x in ref_rows if x.strip())}}
    rep = build(run_id, n, rows, json.loads((run / "summary.json").read_text()),
                json.loads((run / "meta.json").read_text()), json.loads((run / "tree_record.json").read_text()),
                loads, ids, hashlib.sha256(man).hexdigest(), read_tsv(ROOT / "runs/state/load.tsv"), e0,
                placed_ref=ref)
    out = ROOT / "scoreboard/reports" / f"{date}-{CFG['version']}-place-v2-e7-run{n}.json"
    if check:
        same = out.exists() and json.loads(out.read_text()) == json.loads(json.dumps(rep))
        print(json.dumps({"check": "same" if same else "DIFFERENT", "report": str(out.relative_to(ROOT))}))
        return 0 if same else 1
    out.write_text(json.dumps(rep, indent=1) + "\n")
    out.with_suffix(".md").write_text(markdown(rep))
    print(json.dumps({"report": str(out.relative_to(ROOT)), "run": run_id, "n": rep["n"], "P0_pass": rep["P0_pass"],
                      "mean_T2": rep["mean_T2"], "clean": rep["clean"], "stop_rows": rep["stop_rows"],
                      "longest_router": rep["longest_router"], "wall_min": rep["wall"]["wall_min"],
                      "loaded_waves": rep["load"]["loaded_waves"], "checks": len(rep["checks"]),
                      "checks_failed": rep["checks_failed"], "complete": rep["complete_run_for_the_verdict"]}))
    return 0 if not rep["checks_failed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
