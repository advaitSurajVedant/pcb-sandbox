"""line_gain of a placer's 3 stored place-v1 runs against the published grid bar under scorer p1 (pcb-66e).

Reads stored rows and published files only: routes nothing, runs no placer, imports nothing from eval/.
The RULES section of the .md is written by hand before the first run of this tool and is kept as it is (everything
above the marker); this tool appends the results and writes the .json.

usage: uv run python scoreboard/tools/gain_place_p1.py [--check]     (--check: one JSON summary, writes nothing)
exit 2 = a stop condition (nothing written).
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUITE = "place-v1"
SUITE_FILE = ROOT / "eval/suites/place-v1.json"
BAR_FILE = ROOT / "scoreboard/baselines/grid-p1-place-v1.json"
NOISE_FILE = ROOT / "scoreboard/noise/p1-place-v1.json"
NOISE_REPORT = ROOT / "scoreboard/reports/2026-10-10-place-v1-p1-noise.json"
CAND = {"id": "placement-v4", "version": "placement@v4", "commit": "c28ee7c",
        "runs": ["placement-v4-place-v1-p1", "placement-v4-place-v1-p1-aa2", "placement-v4-place-v1-p1-aa3"]}
PIN = "f5d8428"
STEM = ROOT / "scoreboard/reports/2026-10-11-placement-v4-vs-grid-place-v1-p1"
MARK = "<!-- results below"
VS = "grid packing + the pin (bar scoreboard/baselines/grid-p1-place-v1.json, p1, place-v1)"
EPS = 1e-9


class Stop(Exception):
    pass


def jl(p):
    return json.loads(Path(p).read_text())


def r6(x):
    return round(x, 6)


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


def t2(r):
    t = r.get("tiers") or {}
    return 0.0 if not r.get("P0_ok") else float(t.get("T2_legal_completion") or 0.0)


def clean(r):
    return bool(r.get("P0_ok")) and bool((r.get("tiers") or {}).get("clean_pass"))


def fails(r):
    """The guard's failures on one row: P0, T0, T1 (a row with no tiers fails T0)."""
    t = r.get("tiers") or {}
    w = []
    if not r.get("P0_ok"):
        w.append("P0")
    if t.get("T0_integrity_ok") is not True:
        w.append("T0")
    if (t.get("T1_shorts") or 0) > 0:
        w.append("T1")
    return w


def gain(ids, bar, spread, cand, floor, bar_marked=None, cand_marked=None, only=None):
    """The three Gain rules and the guard.

    ids: the boards; bar: {board: {"T2", "T2_by_run", "clean_by_run"}}; spread: {board: sd of T2 on the bar side};
    cand: one {board: row} per candidate run; floor: the noise floor; *_marked: per run, the set of boards marked for
    load (same order as T2_by_run / cand); only: restrict every number to these boards (the guard still reads all).
    """
    use = [b for b in ids if only is None or b in only]
    n = len(use)
    nb = len(next(iter(bar.values()))["T2_by_run"])
    bar_marked = bar_marked or [set() for _ in range(nb)]
    cand_marked = cand_marked or [set() for _ in cand]
    ct = {b: [t2(run[b]) for run in cand] for b in ids}
    cc = {b: [clean(run[b]) for run in cand] for b in ids}
    val = {b: mean(ct[b]) for b in ids}
    barv = {b: float(bar[b]["T2"]) for b in ids}
    guard_fail = {f"run {i + 1}: {b}": fails(run[b]) for i, run in enumerate(cand) for b in ids if fails(run[b])}
    guard = not guard_fail

    bar_mean, cand_mean = mean(barv[b] for b in use), mean(val[b] for b in use)
    thr = max(floor, min(0.01, (1 - bar_mean) / 4))
    rise = cand_mean - bar_mean
    # without the marked rows: per board, each side's mean over its runs not marked on that board
    pairs = []
    for b in use:
        bx = [x for i, x in enumerate(bar[b]["T2_by_run"]) if b not in bar_marked[i]]
        cx = [x for i, x in enumerate(ct[b]) if b not in cand_marked[i]]
        if bx and cx:
            pairs.append(mean(cx) - mean(bx))
    marked_any = set().union(*bar_marked, *cand_marked)
    keep = [b for b in use if b not in marked_any]
    rule1 = {"holds": rise >= thr - EPS, "threshold": r6(thr), "bar_mean_T2": r6(bar_mean),
             "candidate_mean_T2": r6(cand_mean), "rise": r6(rise),
             "rise_without_marked_rows": r6(mean(pairs)) if pairs else None,
             "boards_in_rise_without_marked_rows": len(pairs),
             "rise_over_boards_with_no_marked_row": r6(mean(val[b] - barv[b] for b in keep)) if keep else None,
             "boards_with_no_marked_row": len(keep)}

    bar_any = {b: any(bar[b]["clean_by_run"]) for b in ids}
    first = [b for b in use if all(cc[b]) and not bar_any[b]]
    second = [b for b in use if bar_any[b] and not all(cc[b])]
    rule2 = {"holds": len(first) >= 2 and not second, "clean_on_candidate_3_of_3_not_on_bar_in_any_run": first,
             "clean_on_bar_in_any_run_not_on_candidate_3_of_3": second,
             "candidate_clean_3_of_3": sum(all(cc[b]) for b in use), "bar_clean_in_any_run": sum(bar_any[b] for b in use),
             "bar_clean_3_of_3": sum(all(bar[b]["clean_by_run"]) for b in use),
             "candidate_clean_flips": [b for b in use if any(cc[b]) and not all(cc[b])]}

    up = [b for b in use if val[b] - barv[b] >= 0.10 - EPS]
    up_each = [b for b in up if all(x - barv[b] >= 0.10 - EPS for x in ct[b])]
    fall = [[b, r6(barv[b] - val[b]), r6(max(0.03, 3 * spread[b]))] for b in use
            if barv[b] - val[b] > max(0.03, 3 * spread[b]) + EPS]   # "more than": a fall equal to the bound is inside
    falls_any = sorted(([b, r6(barv[b] - val[b]), r6(max(0.03, 3 * spread[b]))] for b in use
                        if barv[b] - val[b] > EPS), key=lambda x: -x[1])
    rule3 = {"holds": bool(up) and not fall, "up_by_.10_or_more": len(up), "up_boards": up,
             "up_in_each_run_alone": len(up_each), "fall_beyond_bound": fall,
             "falls_inside_bound_board_fall_bound": falls_any if not fall else [x for x in falls_any if x not in fall]}

    hold = [k for k, v in (("rule 1", rule1), ("rule 2", rule2), ("rule 3", rule3)) if v["holds"]]
    if not guard:
        lg = {"verdict": "no", "rule": "guard: a P0, T0 or T1 failure on a candidate row"}
    elif fall:
        lg = {"verdict": "not decided", "rule": "rule 3: a board falls beyond its bound; the lead orders the re-run"}
    elif hold:
        lg = {"verdict": "yes", "rule": " and ".join(hold) + f" (rule 1: mean T2 {rise:+.6f} against {thr:.6f}; "
              f"rule 2: {len(first)} boards newly clean, {len(second)} lost; rule 3: {len(up)} boards up by .10 or "
              f"more, {len(fall)} beyond the fall bound)"}
    else:
        lg = {"verdict": "no", "rule": "no gain rule holds"}
    lg["vs"] = VS
    return {"n": n, "guard_holds": guard, "guard_failures": guard_fail, "floor": floor, "rule1": rule1, "rule2": rule2,
            "rule3": rule3, "rules_that_hold": hold, "line_gain": lg,
            "boards_up_down_same": [sum(val[b] > barv[b] + EPS for b in use), sum(val[b] < barv[b] - EPS for b in use),
                                    sum(abs(val[b] - barv[b]) <= EPS for b in use)],
            "per_board": {b: {"bar_T2": r6(barv[b]), "candidate_T2": r6(val[b]), "diff": r6(val[b] - barv[b]),
                              "candidate_T2_by_run": [r6(x) for x in ct[b]],
                              "bar_T2_by_run": bar[b]["T2_by_run"], "bar_clean_runs": sum(bar[b]["clean_by_run"]),
                              "candidate_clean_runs": sum(cc[b])} for b in use}}


def rows(run, ids, sha):
    """The stored rows of one run, after the stop checks."""
    d = ROOT / "runs/eval" / run / SUITE
    raw = (d / "rows.jsonl").read_bytes()
    out = {}
    for x in raw.decode().splitlines():
        if x.strip():
            r = json.loads(x)
            if r["board"] in out:
                raise Stop(f"{run}: board twice: {r['board']}")
            out[r["board"]] = r
    if len(out) != 34 or sorted(out) != sorted(ids):
        raise Stop(f"{run}: {len(out)} rows, or ids that are not the suite's")
    if hashlib.sha256(raw).hexdigest() != sha:
        raise Stop(f"{run}: rows.jsonl is not the published file (sha256)")
    key = jl(d / "meta.json")["key"]
    if key.get("scorer") != "p1" or (key.get("inner_router") or {}).get("commit") != PIN:
        raise Stop(f"{run}: meta scorer or inner router")
    for b, r in out.items():
        if r.get("scorer") != "p1" or (r.get("inner_router") or {}).get("commit") != PIN:
            raise Stop(f"{run}: {b}: scorer {r.get('scorer')}, inner router {(r.get('inner_router') or {}).get('commit')}")
    return out, key


def build():
    suite_sha = hashlib.sha256(SUITE_FILE.read_bytes()).hexdigest()
    ids = jl(SUITE_FILE)["ids"]
    bar, noise, nrep = jl(BAR_FILE), jl(NOISE_FILE), jl(NOISE_REPORT)
    if not (suite_sha == bar["suite_sha256"] == noise["suite_sha256"]) or len(ids) != 34:
        raise Stop("suite file is not the one the bar and the noise file name")
    if bar["scorer"] != "p1" or noise["scorer"] != "p1" or noise["line_best"]["placer_commit"] != CAND["commit"]:
        raise Stop("bar or noise file: scorer or candidate commit")
    grid = [rows(e["id"], ids, e["rows_sha256"])[0] for e in bar["runs"]]
    pub = {e["id"]: e["rows_sha256"] for e in noise["line_best"]["runs"]}
    cand = []
    for run in CAND["runs"]:
        rs, key = rows(run, ids, pub[run])
        if key.get("source") != "placer" or not str(key.get("commit", "")).startswith(CAND["commit"]):
            raise Stop(f"{run}: not a run of the placer at {CAND['commit']}")
        cand.append(rs)
    for b in ids:   # the bar as published is the mean of the grid's stored rows
        e = bar["boards"][b]
        if abs(e["T2"] - mean(t2(g[b]) for g in grid)) > 1e-6 or e["clean_by_run"] != [clean(g[b]) for g in grid]:
            raise Stop(f"bar value of {b} is not the mean of the grid's 3 stored rows")
        if abs(e["T2"] - mean(e["T2_by_run"])) > 1e-6:
            raise Stop(f"bar value of {b} is not the mean of its T2_by_run")
    floor = noise["groups"]["real"]["noise_floor"]
    if floor != noise["floors"]["champion_grid"] or floor != bar["noise_floor"]:
        raise Stop("floor differs between the noise file and the bar file")
    spread = {b: noise["boards"][b]["T2_spread"] for b in ids}
    marked = (nrep.get("load") or {}).get("marked") or {}
    bm = [set((marked.get(e["id"]) or {}).get("boards") or []) for e in bar["runs"]]
    cm = [set((marked.get(run) or {}).get("boards") or []) for run in CAND["runs"]]
    res = gain(ids, bar["boards"], spread, cand, floor, bm, cm)
    p0fail = set(bar["P0_fail_in_every_run"])
    if bar["P0_differs_between_runs"]:
        raise Stop("the bar's P0 differs between runs: the 'grid places legally' split is not defined")
    legal = gain(ids, bar["boards"], spread, cand, floor, bm, cm, only=set(ids) - p0fail)
    capped = {}
    for e in list(noise["runs"]) + list(noise["line_best"]["runs"]):
        capped[e["id"]] = {"boards_with_a_capped_type": len(e.get("capped_drc_types") or {}),
                           "capped_error_types": e.get("capped_error_types") or {},
                           "censored": e.get("censored") or [], "max_router_wall_s": e.get("max_router_wall_s")}
    below = {b: v["candidate_T2_by_run"] for b, v in res["per_board"].items() if min(v["candidate_T2_by_run"]) < 1 - EPS}
    lost = {}   # why a board counts as lost under rule 2: its error items, from the rows and the stored KiCad DRC files
    for b in res["rule2"]["clean_on_bar_in_any_run_not_on_candidate_3_of_3"]:
        lost[b] = []
        for run, rs in zip(CAND["runs"], cand):
            errs = {}
            for name in ("p0_drc.json", "routed_drc.json"):
                p = ROOT / "runs/eval" / run / SUITE / b / name
                errs[name] = ([[v.get("type"), v.get("description"), [i.get("description") for i in v.get("items", [])]]
                               for v in jl(p).get("violations", []) if v.get("severity") == "error"]
                              if p.exists() else None)
            lost[b].append({"run": run, "T2": t2(rs[b]), "T3": (rs[b].get("tiers") or {}).get("T3_drc_errors"),
                            "t3_by_type": (rs[b].get("t3_kinds") or {}).get("by_type"),
                            "placed_sha256": (rs[b].get("sha256") or {}).get("placed"),
                            "errors_on_the_placed_board": errs["p0_drc.json"],
                            "errors_on_the_routed_board": errs["routed_drc.json"]})
    md = STEM.with_suffix(".md").read_text()
    if MARK not in md:
        raise Stop("the report's RULES section (with its marker) is not on disk: write it first")
    head = md[:md.index(MARK)] + md[md.index(MARK):].splitlines()[0] + "\n"
    rules_text = head[head.index("## RULES"):head.index(MARK)].strip()
    rep = {
        "id": "2026-10-11-placement-v4-vs-grid-place-v1-p1", "kind": "line_gain from stored rows (no run)",
        "task": "pcb-66e", "date": "2026-10-11", "line": "placement", "candidate": CAND,
        "suite": SUITE, "suite_sha256": suite_sha, "scorer": "p1", "evaluator": "e6",
        "p1_release_commit": bar["release_commit"], "inner_router": "fr-keepout v21 (f5d8428, 300 s, seed 0)",
        "bar": {"file": "scoreboard/baselines/grid-p1-place-v1.json", "mean_T2": bar["mean_T2"],
                "runs": [e["id"] for e in bar["runs"]], "P0_fail_in_every_run": sorted(p0fail)},
        "noise": {"file": "scoreboard/noise/p1-place-v1.json", "floor": floor,
                  "spread": "boards.<id>.T2_spread (the grid's)"},
        "rules": rules_text,
        "checks": {"rows_per_run": 34, "runs": len(grid) + len(cand), "rows_sha256_as_published": True,
                   "scorer_p1_on_every_row": True, "inner_router_f5d8428_on_every_row": True,
                   "bar_equals_mean_of_grid_rows": True},
        "guard_holds": res["guard_holds"], "guard_failures": res["guard_failures"],
        "rule1": res["rule1"], "rule2": res["rule2"], "rule3": res["rule3"], "rules_that_hold": res["rules_that_hold"],
        "boards_up_down_same": res["boards_up_down_same"],
        "line_gain": res["line_gain"],
        "hidden_test": "not asked: no path under p1",
        "gate3": "Gain part only, not decided",
        "champions_json": "unchanged (a place-v1 entry waits for the hidden test and the human)",
        "informational_over_the_26_boards_the_grid_places_legally": {
            k: legal[k] for k in ("n", "rule1", "rule2", "rule3", "rules_that_hold", "boards_up_down_same")},
        "load_marks": {"rule": (nrep.get("load") or {}).get("rule"),
                       "bar_runs": {e["id"]: sorted(s) for e, s in zip(bar["runs"], bm) if s},
                       "candidate_runs": {r: sorted(s) for r, s in zip(CAND["runs"], cm) if s}},
        "rule2_lost_detail": lost,
        "candidate_below_T2_1": below,
        "drc_caps_and_censoring_from_the_noise_file": capped,
        "per_board": res["per_board"],
        "generated_by": "scoreboard/tools/gain_place_p1.py",
    }
    return rep, head


def render(rep):
    r1, r2, r3 = rep["rule1"], rep["rule2"], rep["rule3"]
    inf = rep["informational_over_the_26_boards_the_grid_places_legally"]
    lg = rep["line_gain"]
    yn = lambda x: "HOLDS" if x else "does not hold"   # noqa: E731
    caps = rep["drc_caps_and_censoring_from_the_noise_file"]
    out = ["", "## Result", "",
           f"line_gain: {lg['verdict']}; rule: {lg['rule']}; vs: {lg['vs']}", "",
           "hidden_test: not asked: no path under p1. gate3: Gain part only, not decided. scoreboard/champions.json: "
           "unchanged.", "",
           "Checks before the comparison: 6 runs of 34 rows, every rows file the published one (sha256), scorer p1 and "
           "inner router f5d8428 on every row and in every run's key, the bar equal to the mean of the grid's stored "
           "rows. No stop condition met.", "",
           f"Guard: {'holds' if rep['guard_holds'] else 'FAILS'} ({len(rep['guard_failures'])} of 102 placement-v4 "
           "rows with a P0, T0 or T1 failure).", "",
           f"Rule 1 {yn(r1['holds'])}: mean T2 {r1['bar_mean_T2']:.6f} -> {r1['candidate_mean_T2']:.6f}, rise "
           f"{r1['rise']:+.6f} against a threshold of {r1['threshold']:.6f} (floor {rep['noise']['floor']}). Without the "
           f"marked rows: {r1['rise_without_marked_rows']:+.6f} ({r1['boards_in_rise_without_marked_rows']} boards); "
           f"over the {r1['boards_with_no_marked_row']} boards with no marked row on either side: "
           f"{r1['rise_over_boards_with_no_marked_row']:+.6f}.", "",
           f"Rule 2 {yn(r2['holds'])}: {len(r2['clean_on_candidate_3_of_3_not_on_bar_in_any_run'])} boards clean on "
           f"placement-v4 in 3 of 3 and on the grid in no run; "
           f"{len(r2['clean_on_bar_in_any_run_not_on_candidate_3_of_3'])} clean on the grid in a run and not on "
           f"placement-v4 in 3 of 3. Clean counts: placement-v4 {r2['candidate_clean_3_of_3']} (3 of 3), the grid "
           f"{r2['bar_clean_3_of_3']} (3 of 3; {r2['bar_clean_in_any_run']} in any run).",
           "- newly clean: " + (", ".join(r2["clean_on_candidate_3_of_3_not_on_bar_in_any_run"]) or "none"),
           "- lost: " + (", ".join(r2["clean_on_bar_in_any_run_not_on_candidate_3_of_3"]) or "none")]
    for b, per in rep["rule2_lost_detail"].items():
        same = len({x["placed_sha256"] for x in per}) == 1
        out.append(f"  - {b}: T2 by run {[x['T2'] for x in per]}, T3 by run {[x['T3'] for x in per]} "
                   f"({json.dumps(per[0]['t3_by_type'])}); the same placement in the 3 runs: {'yes' if same else 'no'}. "
                   f"Error items on the routed board (run 1): {json.dumps(per[0]['errors_on_the_routed_board'])}. "
                   f"Error items on the placed board before routing (run 1): "
                   f"{json.dumps(per[0]['errors_on_the_placed_board'])}.")
    out += ["",
           f"Rule 3 {yn(r3['holds'])}: {r3['up_by_.10_or_more']} boards up by .10 or more "
           f"({r3['up_in_each_run_alone']} of them in each of the 3 runs taken alone); {len(r3['fall_beyond_bound'])} "
           "beyond the fall bound.",
           "- up: " + (", ".join(r3["up_boards"]) or "none"),
           "- beyond the fall bound (board, fall, bound): " + (json.dumps(r3["fall_beyond_bound"]) if
                                                               r3["fall_beyond_bound"] else "none"),
           "- falls inside the bound (board, fall, bound): " + (json.dumps(r3["falls_inside_bound_board_fall_bound"])
                                                                if r3["falls_inside_bound_board_fall_bound"] else "none"),
           "", f"Boards up / down / same: {' / '.join(str(x) for x in rep['boards_up_down_same'])}.", "",
           "## Not part of the verdict", "",
           f"Over the {inf['n']} boards the grid places legally in every run (the other 8 are the bar's P0 failures, "
           f"T2 = 0): mean T2 {inf['rule1']['bar_mean_T2']:.6f} -> {inf['rule1']['candidate_mean_T2']:.6f}, rise "
           f"{inf['rule1']['rise']:+.6f} against {inf['rule1']['threshold']:.6f} (rule 1 "
           f"{yn(inf['rule1']['holds']).lower()}); "
           f"{len(inf['rule2']['clean_on_candidate_3_of_3_not_on_bar_in_any_run'])} newly clean, "
           f"{len(inf['rule2']['clean_on_bar_in_any_run_not_on_candidate_3_of_3'])} lost (rule 2 "
           f"{yn(inf['rule2']['holds']).lower()}); {inf['rule3']['up_by_.10_or_more']} up by .10 or more, "
           f"{len(inf['rule3']['fall_beyond_bound'])} beyond the fall bound (rule 3 "
           f"{yn(inf['rule3']['holds']).lower()}); up / down / same "
           f"{' / '.join(str(x) for x in inf['boards_up_down_same'])}.", "",
           "Load marks (the noise report's rule: " + str(rep["load_marks"]["rule"]) + "): " +
           "; ".join(f"{k}: {len(v)} boards" for k, v in {**rep["load_marks"]["bar_runs"],
                                                         **rep["load_marks"]["candidate_runs"]}.items()) + ".", "",
           "DRC caps and censoring (from the noise file): capped error types in "
           f"{sum(bool(v['capped_error_types']) for v in caps.values())} of {len(caps)} runs (the capped types are "
           "warnings: no clean status depends on them); censored rows in "
           f"{sum(bool(v['censored']) for v in caps.values())} runs; longest router time "
           f"{max(v['max_router_wall_s'] for v in caps.values())} s of 300.", "",
           "placement-v4 below T2 = 1 in a run (board: its 3 runs): " +
           "; ".join(f"{b}: {v}" for b, v in rep["candidate_below_T2_1"].items()) + ".", "",
           "## Per board", "",
           "| board | bar T2 | placement-v4 T2 | diff | grid clean runs | v4 clean runs |", "|---|---|---|---|---|---|"]
    for b, v in rep["per_board"].items():
        out.append(f"| {b} | {v['bar_T2']:.6f} | {v['candidate_T2']:.6f} | {v['diff']:+.6f} | {v['bar_clean_runs']} | "
                   f"{v['candidate_clean_runs']} |")
    out += ["", "Generated by scoreboard/tools/gain_place_p1.py from the stored rows; numbers in the .json beside "
            "this file."]
    return "\n".join(out) + "\n"


def main(check):
    try:
        rep, head = build()
    except Stop as e:
        print(json.dumps({"STOP": str(e)}))
        return 2
    if not check:
        STEM.with_suffix(".json").write_text(json.dumps(rep, indent=1) + "\n")
        STEM.with_suffix(".md").write_text(head + render(rep))
    r1, r2, r3 = rep["rule1"], rep["rule2"], rep["rule3"]
    print(json.dumps({"written": not check, "line_gain": rep["line_gain"], "guard_holds": rep["guard_holds"],
                      "rule1": [r1["holds"], r1["rise"], r1["threshold"], r1["rise_without_marked_rows"]],
                      "rule2": [r2["holds"], len(r2["clean_on_candidate_3_of_3_not_on_bar_in_any_run"]),
                                len(r2["clean_on_bar_in_any_run_not_on_candidate_3_of_3"])],
                      "rule3": [r3["holds"], r3["up_by_.10_or_more"], len(r3["fall_beyond_bound"])],
                      "up_down_same": rep["boards_up_down_same"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
