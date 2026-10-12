#!/usr/bin/env python3
"""line_gain of placement-v4's 3 place-v2 runs against the grid bar under e7 (pcb-jy5i step 4).

The place-v2 copy of gain_place_e7.py. gain_place_p1.py is loaded as a private copy and its gain(), t2(), clean() and
fails() are used unchanged (the three Gain rules, clean on the bar side, newly clean, lost, the fall bound); the suite,
the bar file, the noise file and the run ids change. Two things are this tool's own, both fixed in the report's RULES
section before any placement-v4 row was read:
- the guard's T0 and T1 part follows program.md as written ("A NEW T0 or T1 failure is never a gain"): new_failures()
  and decide(). The word under the old tool's guard (any T0 or T1 row) is reported beside it;
- placement-v4's own floor from its 3 runs (noise_place_p1.table, noise_e5.group_stats), written to the noise file as
  floors.line_best with the ratio and a line_best block (noise_update()). The word is formed with the champion's floor.

Reads stored rows and published files only: routes nothing, runs no placer, imports nothing from eval/.

usage: uv run python scoreboard/tools/gain_place_v2_e7.py --rules     once: record the sha256 of the report's head
       uv run python scoreboard/tools/gain_place_v2_e7.py [--check]   (--check: one JSON summary, writes nothing)
exit 2 = a stop condition (nothing written); exit 1 = --check found a stored file that differs.
"""
from __future__ import annotations

import datetime
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ME = "scoreboard/tools/gain_place_v2_e7.py"
TASK = "pcb-jy5i"
SUITE = "place-v2"
SUITE_FILE = "eval/suites/place-v2.json"
SUITE_SHA = "de7d9abe620190cd286b9f4b40f2ee9d20c14a67a01a0c83e31b07f0448eb75b"
N = 35
BAR = "scoreboard/baselines/grid-e7-place-v2.json"
NOISE = "scoreboard/noise/e7-place-v2.json"
CAND = {"id": "placement-v4", "version": "placement@v4", "commit": "c28ee7c",
        "runs": [f"placement-v4-place-v2-e7-r{n}" for n in (1, 2, 3)]}
RUN_REPORTS = [f"scoreboard/reports/2026-10-12-placement-v4-place-v2-e7-run{n}.json" for n in (1, 2, 3)]
PIN = "f5d8428"
STEM = "scoreboard/reports/2026-10-12-placement-v4-vs-grid-place-v2-e7"
RULES_FILE = "runs/referee/placement-v4-place-v2/verdict_rules.json"
VS = f"grid packing + the pin (bar {BAR}, p1 beside e7, place-v2)"
PLACED_REF = {3: 1}   # run 3 counts from the main tree because its placed boards equal run 1's (the ruling of step 3)
TREES = ("The 3 runs were scored in different trees ({trees}). The trees differ in h2's three eval/ files "
         "(eval/PROTOCOL.md, eval/holdout_place.py, eval/tests/test_holdout_place.py) and, for run 3, in the main "
         "tree's router/; a run executes neither (the placer runs from the git archive of c28ee7c, the inner router "
         "from the pin's archive tree, and no eval/ module imports router/). The placed boards of the 3 runs are equal "
         "on {same} of {n} boards (sha256).")
UNTOUCHED = ("unchanged: no promotion in this task (as place-v1's first placement verdict, pcb-66e, left them); "
             "champions.json does not name place-v2")


def _tool(name: str):
    spec = importlib.util.spec_from_file_location(f"_{name}_for_gain_place_v2_e7",
                                                  Path(__file__).with_name(f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


G = _tool("gain_place_p1")   # private copies: the published place-v1 tools keep their own names
P = _tool("noise_place_p1")
G.VS = VS
Stop = G.Stop
EPS = G.EPS


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def head_of(md: str) -> str:
    if G.MARK not in md:
        raise Stop("the report's RULES section (with its marker) is not on disk: write it first")
    i = md.index(G.MARK)
    return md[:i] + md[i:].splitlines()[0] + "\n"


def fix_rules(root: Path = ROOT) -> int:
    """Record the sha256 of the report's head, once, before any row is read."""
    p = root / RULES_FILE
    if p.exists():
        print(json.dumps({"STOP": f"{RULES_FILE} exists: the rules are fixed once"}))
        return 2
    head = head_of((root / (STEM + ".md")).read_text())
    rec = {"task": TASK, "tool": ME, "file": STEM + ".md",
           "what": "the head of the .md up to and including the marker line",
           "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "sha256": sha(head.encode())}
    p.write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec))
    return 0


def rules_fixed(head: str, root: Path = ROOT) -> dict:
    p = root / RULES_FILE
    if not p.exists():
        raise Stop(f"{RULES_FILE} is missing: run --rules before any row is read")
    rec = json.loads(p.read_text())
    if rec.get("sha256") != sha(head.encode()):
        raise Stop("the report's head is not the text whose sha256 was recorded")
    return {"file": RULES_FILE, "time": rec["time"], "sha256": rec["sha256"]}


def read_rows(run: str, ids: list, root: Path = ROOT):
    """The stored rows of one run, after the stop checks: ({board: row}, key, sha256 of the file, folder)."""
    d = root / "runs/eval" / run / SUITE
    raw = (d / "rows.jsonl").read_bytes()
    out = {}
    for x in raw.decode().splitlines():
        if x.strip():
            r = json.loads(x)
            if r["board"] in out:
                raise Stop(f"{run}: board twice: {r['board']}")
            out[r["board"]] = r
    if len(out) != N or sorted(out) != sorted(ids):
        raise Stop(f"{run}: {len(out)} rows, or ids that are not the suite's")
    key = json.loads((d / "meta.json").read_text())["key"]
    if (key.get("scorer") != "p1" or (key.get("inner_router") or {}).get("commit") != PIN
            or key.get("manifest_sha256") != SUITE_SHA):
        raise Stop(f"{run}: meta scorer, inner router or suite")
    for b, r in out.items():
        if (r.get("scorer"), r.get("evaluator"), (r.get("inner_router") or {}).get("commit")) != ("p1", "e7", PIN):
            raise Stop(f"{run}: {b}: scorer {r.get('scorer')}, evaluator {r.get('evaluator')} or inner router")
    return out, key, sha(raw), d


def report_rows_differ(rows: dict, rep: dict) -> list:
    """Boards whose stored row is not the line published in the run report (P0, T0, T1, T2, T3, clean)."""
    pub = {x["board"]: x for x in rep.get("rows") or []}
    bad = set(pub) ^ set(rows)
    for b in set(pub) & set(rows):
        r, x = rows[b], pub[b]
        t = r.get("tiers") or {}
        same = (bool(r.get("P0_ok")) == bool(x.get("P0")) and (t.get("T0_integrity_ok") is True) == bool(x.get("T0"))
                and t.get("T1_shorts") == x.get("T1") and t.get("T3_drc_errors") == x.get("T3")
                and G.clean(r) == bool(x.get("clean"))
                and abs(float(t.get("T2_legal_completion") or 0.0) - float(x.get("T2") or 0.0)) < 1e-9)
        if not same:
            bad.add(b)
    return sorted(bad)


def waves_of(rec: dict) -> dict:
    return {k: w for k, w in (rec.get("waves") or {}).items() if k != "summary"}


def waves_problems(run: str, rec: dict) -> list:
    """A wave counts when it is not LOADED and its tree is the release's or passes the tree rule."""
    out = []
    waves = waves_of(rec)
    if not waves:
        out.append(f"{run}: no wave in the tree record")
    for k, w in waves.items():
        if w.get("loaded"):
            out.append(f"{run}: wave {k} is LOADED")
        if not (w.get("same_eval_tree_as_release") or w.get("tree_rule_ok")):
            out.append(f"{run}: wave {k} counts by neither the release tree nor the tree rule")
    return out


def new_failures(ids: list, grid: list, cand: list) -> dict:
    """program.md: 'A new T0 or T1 failure is never a gain.' A T0 or T1 failure on a candidate row is NEW unless the
    bar side fails the same tier on that board in every one of its runs. P0 failures are listed apart. Pure."""
    out = {"P0": [], "new_T0": [], "new_T1": [], "not_new": []}
    for b in ids:
        bar_f = [G.fails(g[b]) for g in grid]
        bar_t1 = [(g[b].get("tiers") or {}).get("T1_shorts") for g in grid]
        for i, run in enumerate(cand):
            f = G.fails(run[b])
            if "P0" in f:
                out["P0"].append({"run": i + 1, "board": b, "reasons": run[b].get("P0_reasons")})
            for tier in ("T0", "T1"):
                if tier in f:
                    e = {"run": i + 1, "board": b, "tier": tier,
                         "candidate_T1": (run[b].get("tiers") or {}).get("T1_shorts"),
                         "bar_fails_by_run": [tier in x for x in bar_f], "bar_T1_by_run": bar_t1}
                    out["not_new" if all(tier in x for x in bar_f) else "new_" + tier].append(e)
    return out


def decide(res: dict, nf: dict) -> dict:
    """The RULES section on gain()'s output and the guard's findings. Pure. With no T0 or T1 failure on a candidate
    row this is gain()'s own line_gain."""
    r1, r2, r3 = res["rule1"], res["rule2"], res["rule3"]
    hold, fall = res["rules_that_hold"], r3["fall_beyond_bound"]
    if nf["P0"]:
        lg = {"verdict": "no", "rule": "guard: a P0 failure on a placement-v4 row (program.md: never a gain)"}
    elif nf["new_T0"] or nf["new_T1"]:
        lg = {"verdict": "no", "rule": "guard: a new T0 or T1 failure on a placement-v4 row (program.md: never a gain)"}
    elif fall:
        lg = {"verdict": "not decided", "rule": "rule 3: a board falls beyond its bound; the lead orders the re-run"}
    elif hold:
        lg = {"verdict": "yes", "rule": " and ".join(hold) + f" (rule 1: mean T2 {r1['rise']:+.6f} against "
              f"{r1['threshold']:.6f}; rule 2: {len(r2['clean_on_candidate_3_of_3_not_on_bar_in_any_run'])} boards "
              f"newly clean, {len(r2['clean_on_bar_in_any_run_not_on_candidate_3_of_3'])} lost; rule 3: "
              f"{r3['up_by_.10_or_more']} boards up by .10 or more, {len(fall)} beyond the fall bound)"}
    else:
        lg = {"verdict": "no", "rule": "no gain rule holds"}
    lg["vs"] = VS
    return lg


def own_floor(ids: list, cand: list, f1: float):
    """The version's own floor from its runs, by the noise tool's arithmetic: (table, group stats, floor, ratio)."""
    tab = P.table(cand, ids)
    gb = P.E5.group_stats(tab, ids, len(cand))
    f2 = gb["noise_floor"]
    return tab, gb, f2, round(max(f1, f2) / min(f1, f2), 3)


def noise_update(noise: dict, tab: dict, gb: dict, f2: float, ratio: float, lead, runs: list) -> dict:
    """The noise file with this tool's keys (line_best, line_best_note, floors.line_best/ratio/for_the_lead)."""
    out = dict(noise)
    out["line_best"] = {"label": "placement-v4: the placement line's best on place-v2, NOT the champion. The Gain "
                                 "rules use the champion's floor (floors.champion_grid).",
                        "version": CAND["version"], "placer_commit": CAND["commit"], "generated_by": ME, "task": TASK,
                        "runs": runs, "groups": {"real": gb}, "boards": P.strip(tab)}
    out["line_best_note"] = (f"written by {ME} ({TASK} step 4) from placement-v4's 3 Referee runs; every other key of "
                             "this file is noise_place_v2_e7.py's")
    out["floors"] = dict(noise["floors"], line_best=f2, ratio=ratio, for_the_lead=lead)
    return out


def build(root: Path = ROOT):
    head = head_of((root / (STEM + ".md")).read_text())
    fixed = rules_fixed(head, root)   # before any row is read
    suite_raw = (root / SUITE_FILE).read_bytes()
    ids = json.loads(suite_raw)["ids"]
    bar, noise = G.jl(root / BAR), G.jl(root / NOISE)
    if not (sha(suite_raw) == SUITE_SHA == bar["suite_sha256"] == noise["suite_sha256"]) or len(ids) != N:
        raise Stop("suite file is not the one the bar and the noise file name")
    if (bar.get("release"), bar.get("evaluator"), bar.get("scorer"), noise.get("evaluator"),
            noise.get("scorer")) != ("e7", "e7", "p1", "e7", "p1"):
        raise Stop("bar or noise file: release, evaluator or scorer")
    if bar["P0_differs_between_runs"]:
        raise Stop("the bar's P0 differs between runs: the 'grid places legally' split is not defined")
    f1 = noise["groups"]["real"]["noise_floor"]
    if f1 != noise["floors"]["champion_grid"] or f1 != bar["noise_floor"]:
        raise Stop("floor differs between the noise file and the bar file")
    grid = []
    for e in bar["runs"]:
        rs, _, s, _ = read_rows(e["id"], ids, root)
        if s != e["rows_sha256"]:
            raise Stop(f"{e['id']}: rows.jsonl is not the published file (sha256)")
        grid.append(rs)
    for b in ids:   # the bar as published is the mean of the grid's stored rows
        e = bar["boards"][b]
        if (abs(e["T2"] - G.mean(G.t2(g[b]) for g in grid)) > 1e-6 or abs(e["T2"] - G.mean(e["T2_by_run"])) > 1e-6
                or e["clean_by_run"] != [G.clean(g[b]) for g in grid]):
            raise Stop(f"bar value of {b} is not the mean of the grid's 3 stored rows")
    cand, per_run, loads = [], [], {}
    for run, rp_path in zip(CAND["runs"], RUN_REPORTS):
        rs, key, s, d = read_rows(run, ids, root)
        if key.get("source") != "placer" or not str(key.get("commit", "")).startswith(CAND["commit"]):
            raise Stop(f"{run}: not a run of the placer at {CAND['commit']}")
        rp = G.jl(root / rp_path)
        if rp.get("run_id") != run or rp.get("complete_run_for_the_verdict") is not True or rp.get("checks_failed"):
            raise Stop(f"{run}: its run report does not say 'complete run for the verdict' with 0 failed checks")
        bad = report_rows_differ(rs, rp)
        if bad:
            raise Stop(f"{run}: rows differ from the lines published in the run report: {bad[:5]}")
        rec = G.jl(d / "tree_record.json")
        wp = waves_problems(run, rec)
        if wp:
            raise Stop("; ".join(wp[:4]))
        waves = waves_of(rec)
        rel = [bool(w.get("same_eval_tree_as_release")) for w in waves.values()]
        info = {"run": run, "run_report": rp_path, "rows_sha256": s,
                "P0_pass": sum(bool(r.get("P0_ok")) for r in rs.values()),
                "T0_fails": sum("T0" in G.fails(r) for r in rs.values()),
                "mean_T2": G.r6(G.mean(G.t2(rs[b]) for b in ids)), "clean": sum(G.clean(r) for r in rs.values()),
                "boards_with_shorts": sorted(b for b in ids if "T1" in G.fails(rs[b])),
                "tree_commits": sorted({str(w.get("tree_commit"))[:7] for w in waves.values()}), "waves": len(waves),
                "counts_by": ("the release tree" if all(rel) else "the tree rule (place_v2_tree_rule.py)"
                              if not any(rel) else "the release tree or the tree rule, wave by wave")}
        if (info["P0_pass"], info["mean_T2"], info["clean"]) != (rp.get("P0_pass"), rp.get("mean_T2"), rp.get("clean")):
            raise Stop(f"{run}: the run report's P0 count, mean T2 or clean count is not the rows'")
        ld = rp.get("load") or {}
        loads[run] = {"load1_before_the_waves": ld.get("pre_load1_range"),
                      "load1_after_the_waves": ld.get("post_load1_range"), "loaded_waves": ld.get("loaded_waves"),
                      "holds": ld.get("holds"),
                      "load_file_samples": [v for _, v in sorted({(x[0], x[1]) for x in ld.get("samples") or []})]}
        cand.append(rs)
        per_run.append(info)
    placed = {b: [(run[b].get("sha256") or {}).get("placed") for run in cand] for b in ids}
    for n, ref in PLACED_REF.items():
        diff = [b for b in ids if placed[b][n - 1] is None or placed[b][n - 1] != placed[b][ref - 1]]
        if diff:
            raise Stop(f"run {n}: placed boards differ from run {ref}'s: {diff[:5]}")
    same_placed = sum(len(set(v)) == 1 and v[0] is not None for v in placed.values())

    spread = {b: noise["boards"][b]["T2_spread"] for b in ids}
    marked = noise.get("marked_for_load") or {}
    bm = [set((marked.get(e["id"]) or {}).get("boards") or []) for e in bar["runs"]]
    cm = [set() for _ in cand]   # no placement-v4 wave is LOADED (a stop condition above)
    res = G.gain(ids, bar["boards"], spread, cand, f1, bm, cm)
    nf = new_failures(ids, grid, cand)
    lg = decide(res, nf)
    p0fail = set(bar["P0_fail_in_every_run"])
    legal = G.gain(ids, bar["boards"], spread, cand, f1, bm, cm, only=set(ids) - p0fail)
    tab, gb, f2, ratio = own_floor(ids, cand, f1)
    big = G.gain(ids, bar["boards"], spread, cand, max(f1, f2), bm, cm)
    moved = [k for k in ("rule1", "rule2", "rule3") if big[k]["holds"] != res[k]["holds"]]
    floor_lead = (f"FOR THE LEAD: the two floors differ by a factor {ratio} (the grid's {f1}, placement-v4's {f2}); "
                  f"gain rules whose yes or no differs under the larger: {', '.join(moved) or 'none'}. The word is "
                  "formed with the champion's floor.") if ratio > 2 or moved else None
    lead = []
    old = res["line_gain"]
    if old["verdict"] != lg["verdict"]:
        lead.append("FOR THE LEAD TO OVERRULE: the two readings of the guard give different words. Under the place-v1 "
                    f"tool's guard (any T0 or T1 failure on a placement-v4 row) the word is {old['verdict'].upper()} "
                    f"({old['rule']}); under program.md's wording ('a new T0 or T1 failure'), which forms this "
                    f"report's word, it is {lg['verdict'].upper()}. I knew of the difference before the rules were "
                    "hashed (RULES, 'What I knew').")
    more = sorted({e["board"] for e in nf["not_new"] if e["tier"] == "T1"
                   and (e["candidate_T1"] or 0) > max(x or 0 for x in e["bar_T1_by_run"])})
    if more:
        lead.append("FOR THE LEAD: on " + ", ".join(more) + " placement-v4 has more shorts in a run than the grid in "
                    "any of its runs; the rule reads the failure, not the count (Guard section).")
    if floor_lead:
        lead.append(floor_lead)
    runs_info = [{"id": x["run"], "rows_sha256": x["rows_sha256"], "mean_T2": x["mean_T2"], "P0_pass": x["P0_pass"],
                  "clean": x["clean"], "run_report": x["run_report"]} for x in per_run]
    noisy = sorted(({"board": b, "T2_by_run": tab[b]["T2_by_run"], "spread": tab[b]["T2_spread"],
                     "clean_by_run": tab[b]["clean_by_run"], "clean_flips": tab[b]["clean_flips"]}
                    for b in ids if tab[b]["noisy"]), key=lambda x: -x["spread"])
    det = lambda r: (r.get("tiers") or {}).get("detail") or {}   # noqa: E731
    open_every = {b: [[det(run[b]).get("unconnected_legal"), det(run[b]).get("required")] for run in cand]
                  for b in ids if all(G.t2(run[b]) < 1 - EPS for run in cand)}
    lost = {b: [{"run": run, "T2": G.t2(rs[b]), "T3": (rs[b].get("tiers") or {}).get("T3_drc_errors"),
                 "error_types": det(rs[b]).get("error_types"), "open": det(rs[b]).get("unconnected_legal")}
                for run, rs in zip(CAND["runs"], cand)]
            for b in res["rule2"]["clean_on_bar_in_any_run_not_on_candidate_3_of_3"]}
    cc = {b: [G.clean(run[b]) for run in cand] for b in ids}
    trees = TREES.format(trees="; ".join(f"run {i + 1}: {', '.join(x['tree_commits'])}, counts by {x['counts_by']}"
                                         for i, x in enumerate(per_run)), same=same_placed, n=len(ids))
    rep = {
        "id": Path(STEM).name, "kind": "line_gain from stored rows (no run)", "task": TASK, "date": "2026-10-12",
        "line": "placement", "candidate": CAND, "suite": SUITE, "suite_sha256": SUITE_SHA, "scorer": "p1",
        "evaluator": "e7", "suite_release_commit": bar.get("suite_release_commit"),
        "inner_router": "fr-keepout v21 (f5d8428, 300 s, seed 0)",
        "bar": {"file": BAR, "mean_T2": bar["mean_T2"], "runs": [e["id"] for e in bar["runs"]],
                "P0_fail_in_every_run": sorted(p0fail)},
        "noise": {"file": NOISE, "floor": f1, "spread": "boards.<id>.T2_spread (the grid's)"},
        "rules": head[head.index("## RULES"):head.index(G.MARK)].strip(), "rules_fixed": fixed,
        "checks": {"rows_per_run": N, "runs": len(grid) + len(cand), "grid_rows_sha256_as_published": True,
                   "scorer_p1_evaluator_e7_inner_router_f5d8428_on_every_row": True,
                   "bar_equals_mean_of_grid_rows": True, "run_reports_complete_and_equal_to_the_rows": True,
                   "no_loaded_wave_and_every_wave_counts_by_a_tree_check": True,
                   "placed_boards_of_run_3_equal_run_1": True, "rules_head_is_the_hashed_text": True},
        "line_gain": lg, "line_gain_under_the_place_v1_tools_guard": old, "for_the_lead": lead,
        "guard": {"reading": "program.md: a P0 failure, or a NEW T0 or T1 failure (new unless the grid fails the same "
                             "tier on that board in every one of its 3 runs), on any placement-v4 row",
                  "holds": not (nf["P0"] or nf["new_T0"] or nf["new_T1"]), "rows": len(cand) * len(ids),
                  "P0_failures": nf["P0"], "new_T0_failures": nf["new_T0"], "new_T1_failures": nf["new_T1"],
                  "failures_that_are_not_new": nf["not_new"],
                  "place_v1_tools_guard_holds": res["guard_holds"],
                  "place_v1_tools_guard_failures": res["guard_failures"]},
        "rule1": res["rule1"], "rule2": res["rule2"], "rule3": res["rule3"], "rules_that_hold": res["rules_that_hold"],
        "boards_up_down_same": res["boards_up_down_same"],
        "floors": {"champion_grid": f1, "line_best_placement_v4": f2, "ratio": ratio,
                   "line_best_se_diff": gb["se_diff"], "line_best_se_diff_run_means": gb["se_diff_run_means"],
                   "champion_se_diff": noise["groups"]["real"]["se_diff"], "gain_rules_use": "champion_grid",
                   "rules_that_differ_under_the_larger_floor": moved, "for_the_lead": floor_lead},
        "per_run": per_run,
        "over_the_3_runs": {"mean_T2": res["rule1"]["candidate_mean_T2"], "P0_pass_by_run": [x["P0_pass"] for x in per_run],
                            "mean_T2_by_run": [x["mean_T2"] for x in per_run],
                            "clean_by_run": [x["clean"] for x in per_run],
                            "clean_in_3_of_3": sum(all(v) for v in cc.values()),
                            "clean_in_any_run": sum(any(v) for v in cc.values())},
        "noisy_boards": noisy, "noisy_count": len(noisy), "largest_spread": gb["max_board_spread"],
        "clean_flip_boards": gb["clean_flip_boards"],
        "open_in_every_run_open_of_required_by_run": open_every,
        "load": {"rule": ((G.jl(root / RUN_REPORTS[0]).get("load") or {}).get("rule")), "by_run": loads},
        "trees": trees, "placed_boards_equal_in_the_3_runs": same_placed,
        "informational_over_the_boards_the_grid_places_legally": {
            k: legal[k] for k in ("n", "rule1", "rule2", "rule3", "rules_that_hold", "boards_up_down_same")},
        "rule2_lost_detail": lost,
        "hidden_test": "not asked: no promotion and no gate in this task",
        "champions_json": UNTOUCHED, "evaluated_txt": UNTOUCHED,
        "per_board": res["per_board"], "generated_by": ME,
    }
    return rep, head, noise_update(noise, tab, gb, f2, ratio, floor_lead, runs_info)


def render(rep: dict) -> str:
    r1, r2, r3, g = rep["rule1"], rep["rule2"], rep["rule3"], rep["guard"]
    inf, lg, fl = rep["informational_over_the_boards_the_grid_places_legally"], rep["line_gain"], rep["floors"]
    old, o3 = rep["line_gain_under_the_place_v1_tools_guard"], rep["over_the_3_runs"]
    yn = lambda x: "HOLDS" if x else "does not hold"   # noqa: E731
    js = lambda x: json.dumps(x) if x else "none"   # noqa: E731
    nn = {}
    for e in g["failures_that_are_not_new"]:
        nn.setdefault((e["board"], e["tier"]), {"cand": {}, "bar": e["bar_T1_by_run"]})["cand"][e["run"]] = e["candidate_T1"]
    out = ["", "## Result", "", f"line_gain: {lg['verdict']}; rule: {lg['rule']}; vs: {lg['vs']}", "",
           f"Under the place-v1 tool's guard (any T0 or T1 failure on a placement-v4 row): {old['verdict']} "
           f"({old['rule']}).", ""]
    out += [x + "\n" for x in rep["for_the_lead"]] or ["No line for the lead.", ""]
    out += ["hidden_test: not asked (no promotion and no gate in this task). scoreboard/champions.json and "
            "scoreboard/evaluated.txt: unchanged.", "",
            f"Checks before the comparison (no stop condition met): {rep['checks']['runs']} "
            f"runs of {rep['checks']['rows_per_run']} rows; the grid's rows files the published ones (sha256); scorer p1, "
            "evaluator e7 and inner router f5d8428 on every row and in every run's key; the bar equal to the mean of the "
            "grid's stored rows; each placement-v4 run report complete with 0 failed checks and equal to its rows; no "
            "LOADED wave and every wave counting by a tree check; run 3's placed boards equal to run 1's; this head "
            f"the text hashed at {rep['rules_fixed']['time']} (sha256 {rep['rules_fixed']['sha256'][:12]}...).", "",
            f"Guard (program.md's wording): {'holds' if g['holds'] else 'FAILS'}. Of {g['rows']} placement-v4 rows: P0 "
            f"failures {len(g['P0_failures'])}, new T0 failures {len(g['new_T0_failures'])}, new T1 failures "
            f"{len(g['new_T1_failures'])}; T0 or T1 failures that are not new (the grid fails the same tier on that "
            f"board in 3 of 3 runs): {len(g['failures_that_are_not_new'])} rows.",
            "- P0 failures: " + js(g["P0_failures"]),
            "- new T0 or T1 failures: " + js(g["new_T0_failures"] + g["new_T1_failures"])]
    out += [f"- not new: {b} ({tier}): shorts on placement-v4 by run {json.dumps(v['cand'])}, on the grid by run "
            f"{json.dumps(v['bar'])}" for (b, tier), v in nn.items()]
    out += ["",
            f"Rule 1 {yn(r1['holds'])}: mean T2 {r1['bar_mean_T2']:.6f} -> {r1['candidate_mean_T2']:.6f}, rise "
            f"{r1['rise']:+.6f} against a threshold of {r1['threshold']:.6f} (floor {rep['noise']['floor']}). Without "
            f"marked rows: {r1['rise_without_marked_rows']:+.6f} ({r1['boards_in_rise_without_marked_rows']} boards; "
            f"{r1['boards_with_no_marked_row']} boards have no marked row).", "",
            f"Rule 2 {yn(r2['holds'])}: {len(r2['clean_on_candidate_3_of_3_not_on_bar_in_any_run'])} boards clean on "
            f"placement-v4 in 3 of 3 and on the grid in no run; "
            f"{len(r2['clean_on_bar_in_any_run_not_on_candidate_3_of_3'])} clean on the grid in a run and not on "
            f"placement-v4 in 3 of 3. Clean counts: placement-v4 {r2['candidate_clean_3_of_3']} (3 of 3), the grid "
            f"{r2['bar_clean_3_of_3']} (3 of 3; {r2['bar_clean_in_any_run']} in any run).",
            "- newly clean: " + (", ".join(r2["clean_on_candidate_3_of_3_not_on_bar_in_any_run"]) or "none"),
            "- lost: " + (", ".join(r2["clean_on_bar_in_any_run_not_on_candidate_3_of_3"]) or "none"),
            "- clean on placement-v4 in some runs only: " + (", ".join(r2["candidate_clean_flips"]) or "none")]
    out += [f"  - lost detail, {b}: " + json.dumps(per) for b, per in rep["rule2_lost_detail"].items()]
    out += ["",
            f"Rule 3 {yn(r3['holds'])}: {r3['up_by_.10_or_more']} boards up by .10 or more "
            f"({r3['up_in_each_run_alone']} of them in each of the 3 runs taken alone); {len(r3['fall_beyond_bound'])} "
            "beyond the fall bound.",
            "- up: " + (", ".join(r3["up_boards"]) or "none"),
            "- beyond the fall bound (board, fall, bound): " + js(r3["fall_beyond_bound"]),
            "- falls inside the bound (board, fall, bound): " + js(r3["falls_inside_bound_board_fall_bound"]),
            "", f"Boards up / down / same: {' / '.join(str(x) for x in rep['boards_up_down_same'])}.", "",
            "## Floors", "",
            f"The word is formed with the champion's floor {fl['champion_grid']} (the grid's SE of a difference of two "
            f"mean T2s: {fl['champion_se_diff']:.6f}). placement-v4's own floor from its 3 runs: SE "
            f"{fl['line_best_se_diff']:.6f} (from the run means: {fl['line_best_se_diff_run_means']:.6f}), floor "
            f"{fl['line_best_placement_v4']}; ratio of the two floors {fl['ratio']}. Gain rules whose yes or no differs "
            f"under the larger floor: {', '.join(fl['rules_that_differ_under_the_larger_floor']) or 'none'}. Written to "
            f"{rep['noise']['file']} (floors.line_best, floors.ratio, line_best).", "",
            "## The 3 runs of placement-v4", "",
            "| run | P0 pass | T0 failures | mean T2 | clean | boards with shorts |", "|---|---|---|---|---|---|"]
    out += [f"| {x['run']} | {x['P0_pass']} of {rep['checks']['rows_per_run']} | {x['T0_fails']} | {x['mean_T2']:.6f} | "
            f"{x['clean']} | {', '.join(x['boards_with_shorts']) or 'none'} |" for x in rep["per_run"]]
    out += ["", f"Over the 3: mean T2 {o3['mean_T2']:.6f}; clean in 3 of 3 runs on {o3['clean_in_3_of_3']} boards, in "
            f"any run on {o3['clean_in_any_run']}.", "",
            f"Noisy boards of placement-v4 (T2 spread above 0 or a clean flip): {rep['noisy_count']} of "
            f"{rep['checks']['rows_per_run']}; largest spread {rep['largest_spread']:.6f}; clean flips on: "
            f"{', '.join(rep['clean_flip_boards']) or 'none'}.", "",
            "| board | run 1 | run 2 | run 3 | spread | clean by run |", "|---|---|---|---|---|---|"]
    out += [f"| {x['board']} | {x['T2_by_run'][0]:.4f} | {x['T2_by_run'][1]:.4f} | {x['T2_by_run'][2]:.4f} | "
            f"{x['spread']:.6f} | {''.join('y' if c else 'n' for c in x['clean_by_run'])} |" for x in rep["noisy_boards"]]
    op = rep["open_in_every_run_open_of_required_by_run"]
    out += ["", f"Boards open (T2 below 1) in every run: {len(op)}. Open connections of required, by run:"]
    out += [f"- {b}: " + ", ".join(f"{a} of {r}" for a, r in v) for b, v in op.items()]
    out += ["", "Load (" + str(rep["load"]["rule"]) + "):"]
    out += [f"- {run}: 1-minute load before the waves {v['load1_before_the_waves']}, after them "
            f"{v['load1_after_the_waves']}; load-file samples {v['load_file_samples']}; LOADED waves "
            f"{v['loaded_waves'] or 'none'}; holds {v['holds']}" for run, v in rep["load"]["by_run"].items()]
    out += ["", rep["trees"], "", "## Not part of the verdict", "",
            f"Over the {inf['n']} boards the grid places legally in every run (the other "
            f"{len(rep['bar']['P0_fail_in_every_run'])} are the bar's P0 failures, T2 = 0): mean T2 "
            f"{inf['rule1']['bar_mean_T2']:.6f} -> {inf['rule1']['candidate_mean_T2']:.6f}, rise "
            f"{inf['rule1']['rise']:+.6f} against {inf['rule1']['threshold']:.6f} (rule 1 "
            f"{yn(inf['rule1']['holds']).lower()}); "
            f"{len(inf['rule2']['clean_on_candidate_3_of_3_not_on_bar_in_any_run'])} newly clean, "
            f"{len(inf['rule2']['clean_on_bar_in_any_run_not_on_candidate_3_of_3'])} lost (rule 2 "
            f"{yn(inf['rule2']['holds']).lower()}); {inf['rule3']['up_by_.10_or_more']} up by .10 or more, "
            f"{len(inf['rule3']['fall_beyond_bound'])} beyond the fall bound (rule 3 "
            f"{yn(inf['rule3']['holds']).lower()}); up / down / same "
            f"{' / '.join(str(x) for x in inf['boards_up_down_same'])}.", "",
            "## Per board", "",
            "| board | bar T2 | placement-v4 T2 | diff | v4 T2 by run | grid clean runs | v4 clean runs |",
            "|---|---|---|---|---|---|---|"]
    out += [f"| {b} | {v['bar_T2']:.6f} | {v['candidate_T2']:.6f} | {v['diff']:+.6f} | "
            f"{', '.join(f'{x:.4f}' for x in v['candidate_T2_by_run'])} | {v['bar_clean_runs']} | "
            f"{v['candidate_clean_runs']} |" for b, v in rep["per_board"].items()]
    out += ["", f"Generated by {ME} (the arithmetic of gain_place_p1.gain(), unchanged) from the stored rows; numbers "
            "in the .json beside this file."]
    return "\n".join(out) + "\n"


def main(argv: list) -> int:
    if "--rules" in argv:
        try:
            return fix_rules()
        except Stop as e:
            print(json.dumps({"STOP": str(e)}))
            return 2
    check = "--check" in argv
    try:
        rep, head, noise = build()
    except Stop as e:
        print(json.dumps({"STOP": str(e)}))
        return 2
    texts = {STEM + ".json": json.dumps(rep, indent=1) + "\n", STEM + ".md": head + render(rep),
             NOISE: json.dumps(noise, indent=1) + "\n"}
    same = {}
    for rel, text in texts.items():
        p = ROOT / rel
        if check:
            same[rel] = (p.read_text() == text) if p.exists() else None
        else:
            p.write_text(text)
    r1, r2, r3, g = rep["rule1"], rep["rule2"], rep["rule3"], rep["guard"]
    print(json.dumps({"written": not check, "same_as_stored": same, "line_gain": rep["line_gain"],
                      "old_guard_word": rep["line_gain_under_the_place_v1_tools_guard"]["verdict"],
                      "guard": [g["holds"], len(g["P0_failures"]), len(g["new_T0_failures"]), len(g["new_T1_failures"]),
                                len(g["failures_that_are_not_new"])],
                      "rule1": [r1["holds"], r1["rise"], r1["threshold"]],
                      "rule2": [r2["holds"], len(r2["clean_on_candidate_3_of_3_not_on_bar_in_any_run"]),
                                len(r2["clean_on_bar_in_any_run_not_on_candidate_3_of_3"])],
                      "rule3": [r3["holds"], r3["up_by_.10_or_more"], len(r3["fall_beyond_bound"])],
                      "up_down_same": rep["boards_up_down_same"],
                      "floors": [rep["floors"]["champion_grid"], rep["floors"]["line_best_placement_v4"],
                                 rep["floors"]["ratio"]],
                      "for_the_lead": len(rep["for_the_lead"])}))
    return 1 if any(v is False for v in same.values()) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
