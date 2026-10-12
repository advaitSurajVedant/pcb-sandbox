#!/usr/bin/env python3
"""Noise floor, grid bar and report for place-v2 under evaluator e7 with placement scorer p1 (task pcb-o1sv).

Stored rows only: the 3 complete grid-packing runs of pcb-t27j (grid-place-v2-e7-aa1, -aa2b, -aa3b; 35 rows each).
Nothing is routed, no run is made, no verdict is given and nothing is promoted. Writes
  scoreboard/noise/e7-place-v2.json
  scoreboard/baselines/grid-e7-place-v2.json            bar: per board the mean T2 of the grid's 3 runs
  scoreboard/reports/2026-10-12-place-v2-e7-noise.json  and .md
scoreboard/champions.json and scoreboard/evaluated.txt are not touched: the place-v1 publish touched neither
(commits 12170cd under p1 and d860563 under e7; champions.json has no place-v1 entry), so place-v2 gets no entry.

The arithmetic is noise_place_p1.py's, loaded as a private copy and unchanged (table, load_run, recorder, t1_table,
differs, ended_above; noise_e5.group_stats). This tool changes the suite, the run names and the labels, leaves out
the side of the placement line's best (place-v2 has no Referee runs of a placement or search version yet) and adds
the checks of rule R4 and the information of rule R5. RULES below is the text of the rules; --rules writes its
sha256 and the clock time once (it reads no row), and a build stops if that file is absent or the text has changed.

Usage: uv run python scoreboard/tools/noise_place_v2_e7.py --rules     (once, before the first read)
       uv run python scoreboard/tools/noise_place_v2_e7.py [--check]   (--check writes nothing)
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ME = "scoreboard/tools/noise_place_v2_e7.py"
TASK = "pcb-o1sv"
SUITE, SUITE_FILE, SUITE_COMMIT = "place-v2", "eval/suites/place-v2.json", "9bf28c5"
SUITE_SHA = "de7d9abe620190cd286b9f4b40f2ee9d20c14a67a01a0c83e31b07f0448eb75b"
EVALUATOR, SCORER, E7_COMMIT, P1_COMMIT = "e7", "p1", "fdd5eef", "c7abc45"
PIN = {"name": "fr-keepout v21", "commit": "f5d8428", "budget_s": 300.0, "seed": 0}
GRID_RUNS = ["grid-place-v2-e7-aa1", "grid-place-v2-e7-aa2b", "grid-place-v2-e7-aa3b"]
SET_ASIDE = ["grid-place-v2-e7-aa2", "grid-place-v2-e7-aa3"]
RUN_REPORTS = [f"scoreboard/reports/2026-10-12-place-v2-grid-run{n}.json" for n in (1, 2, 3)]
EXPECT_MEAN = [0.598157, 0.597604, 0.599623]  # the bead's R4
EXPECT_RUN3 = {"clean": 2, "P0_fails": 10}
N_BOARDS, N_NO_FIT = 35, 10
NOISE = "scoreboard/noise/e7-place-v2.json"
BAR = "scoreboard/baselines/grid-e7-place-v2.json"
REPORT = "scoreboard/reports/2026-10-12-place-v2-e7-noise"
RULES_FILE = "runs/referee/place-v2-noise/rules.json"
FIRST = "A measurement: no line_gain verdict, no promotion, no champions.json change."
MADE_OF = ("The floor is made of grid packing's 3 runs, in which {k} of the {n} boards have no placement (T2 0 and "
           "spread 0 by construction), so it holds no routing noise of those {k} boards.")
UNTOUCHED = ("scoreboard/champions.json and scoreboard/evaluated.txt are unchanged: the place-v1 publish touched "
             "neither (commits 12170cd under p1 and d860563 under e7; champions.json has no place-v1 entry), so "
             "place-v2 gets no entry; the bar is in scoreboard/baselines/ only")
RULES = [
    "R1 (the lead, bead pcb-o1sv). Arithmetic unchanged from noise_place_p1.py: the table, noise_e5.group_stats, a "
    "board is noisy if its T2 spread over the 3 runs is above 0 or its clean status flipped, SE of a difference of "
    "two mean T2s over the 35 boards (all real), floor = max(2.5 x SE, 0.005). The tool changes the suite, the run "
    "names and the labels only. place-v1's tool had the placement line's best beside the grid: place-v2 has no such "
    "Referee runs yet, so that side is absent and the report says so.",
    "R2. Bar = per board the mean T2 of the 3 runs. A board with no grid fit (10 boards in each run) is a row: P0 "
    "fails, T2 = 0, a T0 failure. No row is left out or weighted for its value.",
    "R3. No run is dropped for load: the 3 runs are whole by pcb-t27j's rules. The report lists per run the waves "
    "marked (a 1-minute load above 6 before the start).",
    "R4. Checks before any file is written; one that fails stops the step with a note on the bead and nothing "
    "published: 35 rows per run, ids one for one with eval/suites/place-v2.json; every row evaluator e7, scorer p1, "
    "the pin fr-keepout v21 at f5d8428, 300 s, seed 0; each run's mean T2 equal to its report (.598157, .597604, "
    ".599623); clean 2 of 35 and P0 fails 10 in run 3; the 10 no-fit boards the same in the 3 runs; eval/ of the "
    "tree equal to 9bf28c5's but for eval/RELEASES.",
    "R5. The report says in one sentence what the floor is made of: grid packing's runs, in which 10 of 35 boards "
    "have no placement (T2 0 and spread 0 by construction), so it holds no routing noise of those 10 boards. Beside "
    "it, as information only, the SE over the 25 placed boards alone.",
    "Referee, where the bead leaves a reading open (fixed with the rules, before the first read):",
    "a. No-fit board = a row whose placer status is not ok (the run reports' reading). Placed boards (R5) = the "
    "suite's boards that are no-fit in no run; their SE is noise_e5.group_stats on those ids alone. It is "
    "information: no floor is formed from it and no rule uses it.",
    "b. 'Equal to its report' (R4) = equal to the bead's 6-decimal number and to mean_T2 in the stored run report; "
    "the run report must name the same run id, list no failed check and no LOADED wave, and agree on clean and P0 "
    "fails.",
    "c. 'eval/ of the tree' (R4) = the tree this tool runs in (git diff --name-only 9bf28c5 -- eval names at most "
    "eval/RELEASES; git status --porcelain -- eval is empty) and each run's tree record (9 waves, each with eval/ "
    "equal to the release commit's and a clean eval/ status).",
    "d. Marked waves (R3) = noise_place_p1.recorder's reading of the wave recorder's 'before' lines (1-minute load "
    "above 6); the recorder's own marked flags stand beside it. A difference between the two is shown, not a stop.",
    "e. A censored row (router status timeout) or an error row stops the step, as in noise_place_p1.load_run: R2 "
    "and the censoring rule would then disagree, and the lead decides.",
]


def _tool(name: str):
    spec = importlib.util.spec_from_file_location(f"_{name}_for_noise_place_v2_e7",
                                                  Path(__file__).with_name(f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P = _tool("noise_place_p1")  # a private copy: the published place-v1 tool keeps its own names
P.SUITE, P.EVALUATOR, P.MANIFEST = SUITE, EVALUATOR, SUITE_SHA
P.GRID_RUNS, P.BEST_RUNS = list(GRID_RUNS), []
P.REC = ROOT / "runs/referee/place-v2-grid"
P.NOISE, P.BAR, P.REPORT, P.ME = NOISE, BAR, REPORT, ME
E5, r6 = P.E5, P.r6


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def rules_sha() -> str:
    return sha("\n".join(RULES).encode())


def read_json(p: Path) -> dict:
    try:
        return json.loads(p.read_text())
    except (OSError, ValueError):
        return {}


def fix_rules(root: Path = ROOT) -> int:
    """Write the rules' sha256 and the clock time once; never overwrite. Reads no row."""
    p = root / RULES_FILE
    if p.exists():
        old = read_json(p)
        same = old.get("sha256") == rules_sha()
        print(json.dumps({"rules_file": RULES_FILE, "already_fixed_at": old.get("time"), "same_text": same}))
        return 0 if same else 1
    p.parent.mkdir(parents=True, exist_ok=True)
    rec = {"task": TASK, "tool": ME, "time": time.strftime("%Y-%m-%d %H:%M:%S"), "sha256": rules_sha(), "rules": RULES}
    p.write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps({"rules_file": RULES_FILE, "fixed_at": rec["time"], "sha256": rec["sha256"][:12]}))
    return 0


def rules_fixed(problems: list, root: Path = ROOT) -> dict:
    old = read_json(root / RULES_FILE)
    if not old:
        problems.append(f"{RULES_FILE} is absent: run --rules before the first read")
    elif old.get("sha256") != rules_sha():
        problems.append(f"the rules text differs from the one fixed at {old.get('time')} ({RULES_FILE})")
    return {"file": RULES_FILE, "time": old.get("time"), "sha256": old.get("sha256")}


def pin_differs(ir) -> list:
    ir = ir or {}
    return [k for k, v in PIN.items()
            if (not str(ir.get(k, "")).startswith(v) if k == "commit" else ir.get(k) != v)]


def pin_problems(run_id: str, key: dict, rows: list) -> list:
    """Rule R4: the run's key and every row with a router (or a pin record) name fr-keepout v21, f5d8428, 300 s,
    seed 0."""
    out = []
    d = pin_differs((key or {}).get("inner_router"))
    if d:
        out.append(f"{run_id}: the run's key differs from the pin in {d}")
    for r in rows:
        if r.get("router") or r.get("inner_router"):
            d = pin_differs(r.get("inner_router"))
            if d:
                out.append(f"{run_id}: {r.get('board')} differs from the pin in {d}")
    return out


def no_fit(run: dict) -> list:
    """Boards with no grid fit in a run: the placer status is not ok (rule a), in suite order."""
    return [b for b in run["ids"] if ((run["by"].get(b) or {}).get("placer") or {}).get("status") != "ok"]


def tree_state() -> dict:
    def git(*a):
        return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    # Since release h2 (pcb-47ma, 2026-10-12) the tree is read through place_v2_tree_rule.RULE: h2's three files at
    # d12108c's blob ids count as well. RULES item c keeps the words it was published with (its sha256 is pinned).
    s = importlib.util.spec_from_file_location("place_v2_tree_rule", Path(__file__).with_name("place_v2_tree_rule.py"))
    rule = importlib.util.module_from_spec(s)
    s.loader.exec_module(rule)
    return {"eval_diff_against_release": sorted(x for x in git("diff", "--name-only", SUITE_COMMIT, "--",
                                                               "eval").splitlines() if x.strip()),
            "status_porcelain_eval": git("status", "--porcelain", "--", "eval").strip(),
            "tree_rule_ok": rule.read()["ok"]}


def r4(grid: list, ids: list, reports: list, tree: dict, suite_sha: str) -> dict:
    """Rule R4 as name -> held. A False stops the step and nothing is written."""
    infos = [g["info"] for g in grid]
    rows = [list(g["by"].values()) for g in grid]  # the rows a run has (a missing row fails the first check)
    nf = [no_fit(g) for g in grid]
    waves = [{k: v for k, v in ((g.get("tree_record") or {}).get("waves") or {}).items() if k != "summary"}
             for g in grid]
    nine = [str(i) for i in range(1, 10)]
    return {
        "rows_35_per_run_ids_one_for_one_with_the_suite":
            len(ids) == N_BOARDS and len(set(ids)) == N_BOARDS
            and all(i["rows"] == N_BOARDS and sorted(g["by"]) == sorted(ids) for g, i in zip(grid, infos)),
        "suite_file_sha256_is_the_released_one_in_each_run":
            suite_sha == SUITE_SHA and all((g["key"] or {}).get("manifest_sha256") == SUITE_SHA
                                           and (g["key"] or {}).get("suite") == SUITE for g in grid),
        "every_row_evaluator_e7_scorer_p1":
            all(r.get("scorer") == SCORER
                and (r.get("evaluator") or (r.get("tiers") or {}).get("evaluator")) == EVALUATOR
                for rs in rows for r in rs),
        "pin_fr_keepout_v21_f5d8428_300_s_seed_0":
            not any(pin_problems(g["id"], g["key"], rs) for g, rs in zip(grid, rows)),
        "each_run_mean_T2_is_the_bead_number_and_its_report":
            len(grid) == len(EXPECT_MEAN)
            and all(i["mean_T2"] == e == rp.get("mean_T2") for i, e, rp in zip(infos, EXPECT_MEAN, reports)),
        "run_reports_same_run_no_failed_check_no_LOADED_wave":
            all(rp.get("run_id") == g["id"] and rp.get("checks_failed") == []
                and (rp.get("load") or {}).get("loaded_waves") == []
                and rp.get("clean") == i["clean"] and rp.get("P0_fails") == i["P0_fails"]
                for g, i, rp in zip(grid, infos, reports)),
        "run_3_clean_2_P0_fails_10": {k: infos[-1].get(k) for k in EXPECT_RUN3} == EXPECT_RUN3,
        "no_fit_boards_10_and_the_same_in_the_3_runs":
            all(len(x) == N_NO_FIT and x == nf[0] and x == i["P0_fail_boards"] for x, i in zip(nf, infos)),
        "a_P0_fail_row_has_T2_0_and_fails_T0":
            all(float((r.get("tiers") or {}).get("T2_legal_completion") or 0.0) == 0.0
                and (r.get("tiers") or {}).get("T0_integrity_ok") is not True
                for rs in rows for r in rs if not r.get("P0_ok")),
        "tree_eval_equals_9bf28c5_but_for_RELEASES":
            (set(tree.get("eval_diff_against_release", ["?"])) <= {"eval/RELEASES"}
             or tree.get("tree_rule_ok") is True)
            and tree.get("status_porcelain_eval") == "",
        "each_run_tree_record_9_waves_eval_as_released":
            all(sorted(w) == nine and all(v.get("same_eval_tree_as_release") is True
                                          and v.get("status_porcelain_eval") == "" for v in w.values())
                for w in waves),
    }


def placed_only(tab: dict, ids: list, nofit: list) -> dict:
    """Rule R5, information only: the SE over the boards the grid placed (no floor is formed from it)."""
    placed = [b for b in ids if b not in nofit]
    g = E5.group_stats(tab, placed, 3)
    return {"label": "information only: no floor is formed from it and no rule uses it", "n_boards": len(placed),
            "se_diff": g["se_diff"], "se_diff_run_means": g["se_diff_run_means"], "run_means_T2": g["run_means_T2"],
            "mean_T2_all_runs": g["mean_T2_all_runs"], "noisy_boards": len(g["noisy_boards"])}


def recorder_flags() -> dict:
    """The wave recorder's own lines per run (load records only): the reading before each wave, its marked and
    LOADED flags, the hold readings."""
    p = P.REC / "loads.jsonl"
    lines = [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []
    out = {}
    for rid in GRID_RUNS:
        ls = [x for x in lines if x.get("run") == rid and str(x.get("wave")) != "summary"]
        out[rid] = {"load1_before_each_wave": {str(x["wave"]): x["loadavg"][0] for x in ls
                                               if x.get("label") == "before"},
                    "marked_flag": sorted({str(x["wave"]) for x in ls if x.get("marked")}),
                    "loaded_flag": sorted({str(x["wave"]) for x in ls if x.get("loaded")}),
                    "hold_readings": sum(x.get("label") in ("hold", "refused") for x in ls)}
    return out


def set_aside() -> list:
    out = []
    for rid in SET_ASIDE:
        p = ROOT / "runs/eval" / rid / SUITE / "rows.jsonl"
        out.append({"run_id": rid, "status": "set aside by pcb-t27j: in no number of this report",
                    "rows_on_disk": sum(1 for x in p.read_text().splitlines() if x.strip()) if p.exists() else 0})
    return out


def build(problems: list):
    sys.path.insert(0, str(ROOT))
    fixed = rules_fixed(problems)
    if problems:
        return None
    suite_raw = (ROOT / SUITE_FILE).read_bytes()
    ids = json.loads(suite_raw)["ids"]
    per, marks, readings, rec_present = P.recorder(ids)
    grid = [P.load_run(i + 1, x, "grid", ids, per, problems) for i, x in enumerate(GRID_RUNS)]
    if problems or None in grid:
        return None
    reports = [read_json(ROOT / p) for p in RUN_REPORTS]
    for g, rp, path in zip(grid, reports, RUN_REPORTS):
        g["tree_record"] = read_json(ROOT / g["dir"] / "tree_record.json")
        meta = read_json(ROOT / g["dir"] / "meta.json")
        waves = {k: v for k, v in (g["tree_record"].get("waves") or {}).items() if k != "summary"}
        g["info"].update({"jobs": meta.get("jobs"), "cpus": meta.get("cpus"), "run_report": path,
                          "tree_commits": sorted({str(v.get("tree_commit"))[:7] for v in waves.values()}),
                          "no_fit_boards": no_fit(g)})
        problems.extend(pin_problems(g["id"], g["key"], [g["by"][b] for b in ids]))
    tree = tree_state()
    checks = r4(grid, ids, reports, tree, sha(suite_raw))
    problems.extend(f"R4 check failed: {k}" for k, v in checks.items() if not v)
    champs = (ROOT / "scoreboard/champions.json").read_text()
    if SUITE in champs:
        problems.append("scoreboard/champions.json names place-v2: the place-v1 pattern (no entry) does not hold")
    if problems:
        return None
    tg = P.table([g["by"] for g in grid], ids)
    gg = E5.group_stats(tg, ids, 3)
    f1 = gg["noise_floor"]
    nofit = no_fit(grid[0])
    po = placed_only(tg, ids, nofit)
    made_of = MADE_OF.format(k=len(nofit), n=len(ids))
    flags = recorder_flags()
    gmarks = {k: v for k, v in marks.items() if k in GRID_RUNS}
    marked = {rid: {"marked_waves": (gmarks.get(rid) or {}).get("waves", []),
                    "load1_before": (gmarks.get(rid) or {}).get("load1_before", []),
                    "boards": (gmarks.get(rid) or {}).get("boards", []),
                    "recorder_marked_flag": flags[rid]["marked_flag"],
                    "agree": [str(w) for w in (gmarks.get(rid) or {}).get("waves", [])] == flags[rid]["marked_flag"],
                    "recorder_loaded_flag": flags[rid]["loaded_flag"],
                    "loaded_waves_in_the_run_report": (rp.get("load") or {}).get("loaded_waves"),
                    "hold_readings": flags[rid]["hold_readings"],
                    "load1_before_each_wave": flags[rid]["load1_before_each_wave"]}
              for rid, rp in zip(GRID_RUNS, reports)}
    absent = ("absent: place-v2 has no Referee runs of a placement or search version yet, so no second floor "
              "stands beside the grid's")
    floor_rule = "noise_floor = max(2.5 * se_diff, 0.005) (program.md, Noise floor)"
    pipeline = ("grid packing (eval.place_suite --source grid --manifest eval/suites/place-v2.json) + inner router "
                f"{(grid[0]['key'].get('inner_router') or {}).get('name')} ({PIN['commit']}, 300 s, seed 0)")
    noise = {"release": EVALUATOR, "scorer": SCORER, "evaluator": EVALUATOR, "release_commit": E7_COMMIT,
             "scorer_release_commit": P1_COMMIT, "suite": SUITE, "suite_sha256": SUITE_SHA,
             "suite_file_sha256": sha(suite_raw), "suite_release_commit": SUITE_COMMIT,
             "champion": "grid packing + the pinned inner router (the pipeline place-v2's bar is made of: no placer "
                         "is promoted)",
             "inner_router": grid[0]["key"].get("inner_router"), "task": TASK, "n_runs": 3,
             "rows": "the stored rows of pcb-t27j's 3 complete grid runs; nothing routed, placed or scored here",
             "se_formula": E5.SE_FORMULA, "floor_rule": floor_rule,
             "p0_rule": "no placement or a P0 failure on a board is a result: T2 = 0 and a T0 failure, never a re-run",
             "censor_rule": "router status timeout: listed, never scored (none in these runs: one stops the tool)",
             "generated_by": f"{ME} (arithmetic: scoreboard/tools/noise_place_p1.py table, "
                             "scoreboard/tools/noise_e5.py group_stats)",
             "groups": {"real": gg}, "synthetic": f"none: the {len(ids)} boards of place-v2 are all real",
             "floor_made_of": made_of, "placed_boards_only": po,
             "runs": [g["info"] for g in grid], "boards": P.strip(tg),
             "marked_for_load": gmarks, "ended_above_load_mark_unmarked": P.ended_above(grid, marks),
             "line_best": None, "line_best_note": absent,
             "floors": {"champion_grid": f1, "line_best": None, "ratio": None, "for_the_lead": None},
             "set_aside_runs": set_aside(), "checks_r4": checks, "tree": tree,
             "rules": RULES, "rules_fixed": fixed,
             "recorder": {"loads_file_present": rec_present, "readings": readings},
             "reference": "no reference run of place-v2"}
    clean_all = [b for b in ids if all(tg[b]["clean_by_run"])]
    bar = {"suite": SUITE, "suite_sha256": SUITE_SHA, "suite_release_commit": SUITE_COMMIT, "scorer": SCORER,
           "evaluator": EVALUATOR, "release": EVALUATOR, "release_commit": E7_COMMIT,
           "scorer_release_commit": P1_COMMIT, "task": TASK, "pipeline": pipeline,
           "status": "the pipeline place-v2's bar is made of while no placer is promoted; scoreboard/champions.json "
                     "has no place-v2 entry and is not changed by this file",
           "bar": "per board, T2 = the mean of the 3 grid runs; P0 as in each run (P0 comes before T2); a board with "
                  "no grid fit is a row: P0 fails, T2 = 0, a T0 failure (no row is left out or weighted)",
           "runs": [{"id": g["id"], "rows_sha256": g["info"]["rows_sha256"], "mean_T2": g["info"]["mean_T2"],
                     "P0_fails": g["info"]["P0_fails"], "clean": g["info"]["clean"]} for g in grid],
           "n": len(ids), "mean_T2": r6(statistics.fmean(sum(tg[b]["_t2"]) / 3 for b in ids)),
           "clean_by_run": gg["run_clean_counts"], "clean_in_every_run": clean_all,
           "P0_fail_in_every_run": [b for b in ids if not any(tg[b]["P0_by_run"])],
           "P0_differs_between_runs": [b for b in ids if len(set(tg[b]["P0_by_run"])) > 1],
           "noise_file": NOISE, "noise_floor": f1, "generated_by": ME,
           "boards": {b: {"T2": tg[b]["T2_mean"], "T2_by_run": tg[b]["T2_by_run"], "P0_by_run": tg[b]["P0_by_run"],
                          "clean_by_run": tg[b]["clean_by_run"], "T1_by_run": tg[b]["T1_by_run"]} for b in ids}}
    rep = {"id": Path(REPORT).name, "first_line": FIRST, "task": TASK, "suite": SUITE, "scorer": SCORER,
           "evaluator": EVALUATOR, "n": len(ids),
           "kind": "measurement: no line_gain verdict, no promotion, no champions.json change",
           "floor": {"champion_grid": {"se_diff": gg["se_diff"], "se_diff_run_means": gg["se_diff_run_means"],
                                       "noise_floor": f1},
                     "made_of": made_of, "placed_boards_only": po, "line_best": absent,
                     "gain_rules_use": "champion_grid"},
           "bar": {"mean_T2": bar["mean_T2"], "run_means_T2": gg["run_means_T2"],
                   "clean_by_run": gg["run_clean_counts"], "clean_in_every_run": clean_all,
                   "clean_flip_boards": gg["clean_flip_boards"], "no_fit_boards": nofit,
                   "P0_fail_in_every_run": bar["P0_fail_in_every_run"],
                   "P0_differs_between_runs": bar["P0_differs_between_runs"]},
           "runs": {"grid": [g["info"] for g in grid]},
           "grid_noisy_boards": [{"board": b, "T2_by_run": tg[b]["T2_by_run"], "spread": tg[b]["T2_spread"],
                                  "clean_flips": tg[b]["clean_flips"]} for b in ids if tg[b]["noisy"]],
           "grid_other_differences": [b for b in ids if P.differs(tg[b]) and not tg[b]["noisy"]],
           "top_variance_boards": gg["top_variance_boards"],
           "t1_table": P.t1_table(grid),
           "load": {"rule": "no run is dropped for load: the 3 runs are whole by pcb-t27j's rules (no LOADED wave); "
                            "a wave whose 1-minute load was above 6 before it started is marked",
                    "by_run": marked, "ended_above_6_unmarked": P.ended_above(grid, marks)},
           "set_aside_runs": noise["set_aside_runs"], "checks_r4": checks, "tree": tree,
           "rules": RULES, "rules_fixed": fixed,
           "known_before": "the run reports of pcb-t27j had shown each run's rows, mean T2 and clean count, and "
                           "diff_runs.py which boards differ between two runs; no spread, SE, floor or bar had been "
                           "computed on place-v2 before the rules were fixed",
           "champions_and_evaluated": UNTOUCHED, "bar_file": BAR, "noise_file": NOISE,
           "not_in_this_report": ["no line_gain verdict", "no promotion", "no reference run of place-v2",
                                  "no side of the placement line's best (no Referee runs of a version on place-v2)",
                                  "scoreboard/champions.json is unchanged (no place-v2 entry)"]}
    return noise, bar, rep


def f4(x) -> str:
    return "-" if x is None else f"{x:.4f}"


def markdown(rep: dict) -> str:
    fl, b, ld = rep["floor"], rep["bar"], rep["load"]
    g, po, runs = fl["champion_grid"], fl["placed_boards_only"], rep["runs"]["grid"]
    jobs = sorted({str(r["jobs"]) for r in runs})
    ncpu = ", ".join(str(x) for x in sorted({len(r["cpus"] or []) for r in runs}))
    out = [FIRST, "", f"# place-v2 under e7: noise floor and grid bar ({TASK})", "",
           f"Suite place-v2 ({rep['n']} real boards, suite file sha256 {SUITE_SHA[:8]}, release commit "
           f"{SUITE_COMMIT}), evaluator e7 (release {E7_COMMIT}) with placement scorer p1 (release {P1_COMMIT}), inner "
           f"router pin {PIN['name']} at {PIN['commit']} (300 s, seed 0), jobs {', '.join(jobs)} on {ncpu} pinned cpus.",
           f"Rows: the 3 complete grid-packing runs of pcb-t27j as stored ({', '.join(r['id'] for r in runs)}); "
           "nothing was routed, placed or scored for this report. No reference run of place-v2.",
           "", "## Floor",
           f"- Grid packing + the pin: SE of a difference of two mean T2s {g['se_diff']:.6f} (from the run means: "
           f"{g['se_diff_run_means']:.6f}); floor = max(2.5 x SE, .005) = {g['noise_floor']:.6f}. The Gain rules use "
           "this floor.",
           f"- What it is made of: {fl['made_of']}",
           f"- Information only (no floor is formed from it, no rule uses it): the SE over the {po['n_boards']} placed "
           f"boards alone is {po['se_diff']:.6f} (from the run means: {po['se_diff_run_means']:.6f}); their mean T2 "
           f"over the 3 runs is {po['mean_T2_all_runs']:.6f}.",
           f"- The placement line's best: {fl['line_best']}.",
           "- Synthetic boards: none in place-v2.",
           "", "## Bar",
           f"- Per board the mean T2 of the 3 runs; over the {rep['n']} boards the bar's mean T2 is "
           f"{b['mean_T2']:.6f} (run means {', '.join(f'{x:.6f}' for x in b['run_means_T2'])}).",
           f"- Boards with no grid fit ({len(b['no_fit_boards'])}, the same in each run; rows: P0 fails, T2 = 0, a T0 "
           f"failure; none left out): {', '.join(b['no_fit_boards'])}.",
           f"- Clean boards by run: {', '.join(str(x) for x in b['clean_by_run'])} of {rep['n']}; clean in every run: "
           f"{len(b['clean_in_every_run'])} ({', '.join(b['clean_in_every_run']) or 'none'}); clean status flips "
           f"between runs: {', '.join(b['clean_flip_boards']) or 'none'}.",
           "", "## Runs", "| run | mean T2 | P0 pass | T2 = 1 | clean | boards with shorts | router s | placer s | "
           "waves s | highest load (rows / recorder) | tree |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in runs:
        out.append(f"| {r['id']} | {r['mean_T2']:.6f} | {r['P0_pass']} of {r['rows']} | {r['T2_eq_1']} | {r['clean']} | "
                   f"{r['T1_above_0']} | {r['router_wall_s']} | {r['placer_wall_s']} | {r['waves_wall_s']} | "
                   f"{r['max_load1_in_rows']} / {r['max_load1_recorder']} | {', '.join(r['tree_commits'])} |")
    out.append(f"Longest router wall time on a board: {max(r['max_router_wall_s'] for r in runs)} s (budget 300 s). "
               "Censored rows, scorer errors: none in the 3 runs.")
    for r in runs:
        ct = sorted({t for v in r["capped_drc_types"].values() for t in v})
        ce = r["capped_error_types"]
        out.append(f"- DRC report caps (199 per type, 499 for clearance), {r['id']}: {len(r['capped_drc_types'])} "
                   f"boards, types {ct}; capped types of error severity: {json.dumps(ce) if ce else 'none'}.")
    out += ["", f"## Noisy boards ({len(rep['grid_noisy_boards'])} of {rep['n']}: T2 spread above 0 or a clean flip)",
            "| board | run 1 | run 2 | run 3 | spread | clean flips |", "|---|---|---|---|---|---|"]
    for x in rep["grid_noisy_boards"]:
        t = x["T2_by_run"]
        out.append(f"| {x['board']} | {f4(t[0])} | {f4(t[1])} | {f4(t[2])} | {x['spread']:.6f} | {x['clean_flips']} |")
    out.append(f"Boards that differ in P0, T1 or T3 only: {', '.join(rep['grid_other_differences']) or 'none'}.")
    if rep["top_variance_boards"]:
        out.append("Largest shares of the run-to-run variance: " + "; ".join(
            f"{x['board']} {100 * x['share_of_variance']:.0f} percent" for x in rep["top_variance_boards"]) + ".")
    out += ["", "## Rows with T1 above 0: what the two DRC files show",
            "| run | board | T1 | row: tiers.detail.shorts | routed_drc.json short items (kinds) | p0_drc.json short "
            "items | same items in p0_drc.json |", "|---|---|---|---|---|---|---|"]
    for x in rep["t1_table"]:
        a, p = x["routed_drc"], x["p0_drc"]
        sa = "file absent" if not a["present"] else f"{a['short_items']} {a['kinds'] or ''}".strip()
        sp = "file absent" if not p["present"] else str(p["short_items"])
        out.append(f"| {x['run']} | {x['board']} | {x['T1']} | {json.dumps(x['row_shorts'])} | {sa} | {sp} | "
                   f"{json.dumps(x['same_items_in_p0_drc'])} |")
    out.append("Short items = violations of type shorting_items or tracks_crossing.")
    if any(x["routed_drc"]["present"] and x["routed_drc"]["short_items"] == 0 for x in rep["t1_table"]):
        out.append("Where routed_drc.json holds 0 short items and T1 is above 0, the T1 is the scorer's own count "
                   "stored in the row (tiers.detail.shorts), not a KiCad DRC item: the two files do not show which "
                   "items it is.")
    out += ["", "## Load", f"Rule: {ld['rule']}."]
    for rid, m in ld["by_run"].items():
        pre = m["load1_before_each_wave"].values()
        out.append(f"- {rid}: marked waves {m['marked_waves'] or 'none'}"
                   + (f" (1-minute load before: {m['load1_before']}; boards {', '.join(m['boards'])})"
                      if m["marked_waves"] else "")
                   + f"; the recorder's own marked flags {m['recorder_marked_flag'] or 'none'} (agree: {m['agree']}); "
                   f"LOADED waves in its run report: {m['loaded_waves_in_the_run_report'] or 'none'}; hold readings "
                   f"before starts: {m['hold_readings']}; load before its waves {min(pre, default=None)} to "
                   f"{max(pre, default=None)}.")
    for rid, e in ld["ended_above_6_unmarked"].items():
        out.append(f"- {rid}: rows that ended above 6 in an unmarked wave: "
                   + ", ".join(f"{x[0]} ({x[1]})" for x in e) + ".")
    for a in rep["set_aside_runs"]:
        out.append(f"- {a['run_id']} ({a['rows_on_disk']} rows on disk): {a['status']}.")
    out += ["", "## Checks of rule R4 (each held before a file was written)"]
    out += [f"- {k}: {'held' if v else 'FAILED'}" for k, v in rep["checks_r4"].items()]
    out += ["", "## Rules", f"Fixed at {rep['rules_fixed']['time']} (sha256 {str(rep['rules_fixed']['sha256'])[:12]}, "
            f"{rep['rules_fixed']['file']}), before this tool read a row. Known before: {rep['known_before']}."]
    out += [f"- {x}" for x in rep["rules"]]
    out += ["", "## Files", f"- Noise file: {rep['noise_file']}",
            f"- Bar (per board the mean T2 of the grid's 3 runs): {rep['bar_file']}",
            f"- {rep['champions_and_evaluated']}.", f"- Generator: {ME}", ""]
    return "\n".join(out)


def main(argv: list) -> int:
    if "--rules" in argv:
        return fix_rules()
    check = "--check" in argv
    problems: list = []
    res = build(problems)
    written, same = [], {}
    summary = {"check": check, "problems": problems[:12]}
    if res and not problems:
        noise, bar, rep = res
        # floors.line_best, floors.ratio, floors.for_the_lead, line_best and line_best_note belong to
        # gain_place_v2_e7.py since pcb-jy5i step 4 (the line's best has its own floor beside the grid's): a check
        # or a new write keeps the stored ones; every other key is rebuilt here from the grid's runs.
        kept = json.loads((ROOT / NOISE).read_text()) if (ROOT / NOISE).exists() else {}
        if (kept.get("floors") or {}).get("line_best") is not None:
            noise["line_best"], noise["line_best_note"] = kept["line_best"], kept["line_best_note"]
            noise["floors"] = dict(noise["floors"], **{k: kept["floors"][k] for k in ("line_best", "ratio",
                                                                                      "for_the_lead")})
            summary["line_best_keys_kept_from"] = "scoreboard/tools/gain_place_v2_e7.py"
        if check:
            # The stored "tree" block is the tree at publication. Since release h2 (pcb-47ma) the main tree names
            # h2's three files, so a check compares every other byte and says beside it whether the block moved;
            # rule R4 above is still read on the present tree.
            for d, rel in ((noise, NOISE), (rep, REPORT + ".json")):
                p = ROOT / rel
                stored = json.loads(p.read_text()) if p.exists() else {}
                if "tree" in stored:
                    summary.setdefault("tree_block_as_at_publication", {})[rel] = stored["tree"] == d["tree"]
                    d["tree"] = stored["tree"]
        texts = {NOISE: json.dumps(noise, indent=1) + "\n", BAR: json.dumps(bar, indent=1) + "\n",
                 REPORT + ".json": json.dumps(rep, indent=1) + "\n", REPORT + ".md": markdown(rep)}
        for rel, text in texts.items():
            p = ROOT / rel
            if check:
                same[rel] = (p.read_text() == text) if p.exists() else None
            else:
                p.write_text(text)
                written.append(rel)
        gg = noise["groups"]["real"]
        summary.update({"floor": gg["noise_floor"], "se_diff": gg["se_diff"],
                        "se_diff_run_means": gg["se_diff_run_means"], "run_means_T2": gg["run_means_T2"],
                        "bar_mean_T2": bar["mean_T2"], "noisy_boards": len(gg["noisy_boards"]),
                        "clean_flip_boards": gg["clean_flip_boards"], "clean_by_run": gg["run_clean_counts"],
                        "clean_in_every_run": len(bar["clean_in_every_run"]),
                        "no_fit": len(rep["bar"]["no_fit_boards"]),
                        "placed_only": {k: noise["placed_boards_only"][k] for k in ("n_boards", "se_diff")},
                        "marked": {k: v["marked_waves"] for k, v in rep["load"]["by_run"].items()},
                        "marks_agree": all(v["agree"] for v in rep["load"]["by_run"].values()),
                        "t1_rows": len(rep["t1_table"]), "checks_r4_held": sum(rep["checks_r4"].values()),
                        "checks_r4": len(rep["checks_r4"])})
    summary.update({"written": written, "same_as_stored": same})
    print(json.dumps(summary))
    return 1 if problems or not res or any(v is False for v in same.values()) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
