#!/usr/bin/env python3
"""e6 bar of the champion fr-keepout@v21 and e6 reference rows, from stored runs and boards only (pcb-npg step 3;
program.md "Plateau and pivot rules": New champion).

usage: uv run python scoreboard/tools/rows_e6.py [--check]      (--check writes nothing)

Champion   fr-keepout@v21 (router f5d8428): runs/eval/fr-keepout@v21-e6-aa{1,2,3}/{dev-v2,dev}/summary.json, the
           per-board cpu.json and the job record runs/referee/e6-aa/job1-record.json. Per board the bar is the mean
           T2 of its 3 runs. Nothing is routed or re-scored. The row arithmetic is scoreboard/tools/rows_e5.py,
           unchanged: this script loads a private copy of that module under the e6 names (the module that
           test_rows_e5 imports keeps its e5 globals), as noise_e6.py does with noise_e5.py.
Reference  plain Freerouting 2.4.1 has NO run under e6. Its e6 rows are the boards of its one e5 run
           (runs/eval/freerouting-2.4.1-e5-aa1) re-scored with e6's eval.metrics.tiers() by
           scoreboard/tools/tiers_rescore.py --run (KiCad DRC on copies, no routing; tables under RESCORE_DIR).
           A row is taken only if the re-scored input and routed sha256 are the e5 row's. The files say "re-score".

Checks (any failure: nothing is written, exit 1): the checks of rows_e5.build_champion and read_run (evaluator,
release commit, publish.status, canary gate, job record, router commit, row counts, same boards and inputs,
compare.aggregate of each run's rows = its stored aggregate, rows = scoreboard/noise/e6-<suite>.json board by board,
group means = the noise file's to 5 decimals, EXPECTED); eval/compare.py and eval/baselines/publish.py equal to the
release commit; the re-score ran with a clean eval/ whose only differences from the release commit are the placement
scorer's files (P1_FILES); only rows that were error rows under e5 may differ from their e5 row; the v21 e5 report
still holds line_gain yes and the hidden test's yes. Prints one JSON line.

Writes scoreboard/baselines/fr-keepout-v21-e6-{dev-v2,dev-v1}.json, freerouting-2.4.1-e6-{dev-v2,dev-v1}.json,
scoreboard/champions.json (e6 block; the e5 block moves under "previous"; smoke-v1 is not touched), REPORT and
DETAILS. A second run writes the same bytes.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard/tools"))

RELEASE = "e6"
RELEASE_COMMIT = "cce1b7c"  # eval/RELEASES e6 release commit = each run's eval_commit
EVAL_TREE = "cce1b7c"
PRUNE_CAP = 200
CHAMPION = "fr-keepout@v21"
SPEC_VERSION = 21
ROUTER_COMMIT = "f5d8428"
CH_RUNS = ["fr-keepout@v21-e6-aa1", "fr-keepout@v21-e6-aa2", "fr-keepout@v21-e6-aa3"]
REF = "freerouting-2.4.1"
REF_RUN = "freerouting-2.4.1-e5-aa1"  # an e5 run: its boards are re-scored, it is never called an e6 run
SUITES = {"dev-v2": ("dev-v2", 56), "dev-v1": ("dev", 97)}  # label -> (run_suite folder, expected rows)
RECORD_DIR = "runs/referee/e6-aa"
RECORDS = ["job1-record.json"]
RESCORE_DIR = "runs/referee/e6-aa/ref-rescore"
REPORT = "scoreboard/reports/2026-10-11-e6-champion-rows.md"
DETAILS = "runs/referee/e6-aa/rows_e6.out.json"
TASK = "pcb-npg step 3"
GENERATED_BY = "scoreboard/tools/rows_e6.py (row arithmetic: scoreboard/tools/rows_e5.py)"
TODAY = "2026-10-11"
# mean of the run means in scoreboard/noise/e6-<suite>.json (published in step 2), 5 decimals
EXPECTED = {("dev-v2", "real"): 0.95096, ("dev-v1", "real"): 0.98287, ("dev-v1", "synthetic"): 1.0}
RELEASE_FILES = ["eval/compare.py", "eval/baselines/publish.py"]
# every eval/ file that differs from the e6 release commit: the placement scorer p1, released beside e6
P1_FILES = {"eval/PROTOCOL.md", "eval/README.md", "eval/RELEASES", "eval/e2e.py", "eval/grid_pack.py",
            "eval/make_place_v1.py", "eval/place_suite.py", "eval/place_v1_make_input.py",
            "eval/suites/place-v1.json", "eval/tests/test_e2e.py", "eval/tests/test_grid_pack.py",
            "eval/tests/test_p1_release.py", "eval/tests/test_place_v1.py"}
V21_E5_REPORT = "scoreboard/reports/2026-10-10-fr-keepout-v21-e5.json"
HIDDEN_TEST = {"decision": "promote-fr-keepout-v21", "need": "not-worse", "answer": "yes"}
DEFECT_BOARD = "prog-cc"  # name part; pad drill offset ignored by the released scorer (pcb-t83)
DEFECT_NOTE = ("known scorer defect, kept: the released scorer (e5, e6) ignores a pad's drill offset and reports a "
               "false eval_net_mismatch on this board (pcb-t83, pcb-vzyj; request 'Pad model with drill offset' open "
               "in comms/rfc/). The bar keeps the released scorer's rows; the defect is on both sides of any e6 "
               "comparison (lead PLAN c20261011-050054). If a release takes the pad model, the bar is published "
               "again under that release.")
AA2_NOTE = ("a load window lies inside aa2's dev-v2 run (scoreboard/noise/e6-dev-v2.json load_window; pcb-y6d): a "
            "cost of the load is neither shown nor ruled out; aa2 stays in the floor and in the bar (lead REVIEW "
            "c20261010-163057; the human's 'accepted' of 2026-10-10 17:23 leaves that default).")
DECIDED_BY = ("promote of fr-keepout@v21 over fr-keepout@v16, decided under e5: line_gain yes against the e5 bar "
              f"({V21_E5_REPORT}, pcb-pfo) and the hidden test's yes (hidden_test: decision promote-fr-keepout-v21, "
              "need not-worse, answer yes; pcb-t4e; the human confirmed that the e5 yes decides, 7ed33a3). Rows "
              "under e6: three A/A runs of fr-keepout@v21, pcb-npg steps 1 to 3 (lead PLAN c20261011-050054). "
              "pcb-npg holds no verdict and no hidden-test run.")


def champ_file(label):
    return f"scoreboard/baselines/fr-keepout-v21-{RELEASE}-{label}.json"


def ref_file(label):
    return f"scoreboard/baselines/{REF}-{RELEASE}-{label}.json"


def load_core():
    """A private copy of rows_e5.py with the e6 names."""
    spec = importlib.util.spec_from_file_location("_rows_core_e6", Path(__file__).with_name("rows_e5.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.ROOT, m.HERE, m.RELEASE, m.RELEASE_COMMIT, m.EVAL_TREE = ROOT, ROOT / RECORD_DIR, RELEASE, RELEASE_COMMIT, EVAL_TREE
    m.CHAMPION, m.ROUTER_COMMIT, m.CH_RUNS, m.SUITES = CHAMPION, ROUTER_COMMIT, list(CH_RUNS), dict(SUITES)
    m.EXPECTED, m.TODAY, m.champ_file, m.ref_file = dict(EXPECTED), TODAY, champ_file, ref_file
    return m


def git(*args):
    p = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else None


def last_json(path: Path) -> dict:
    if path.exists():
        for line in reversed(path.read_text(errors="replace").splitlines()):
            if line.startswith('{"name"'):
                return json.loads(line)
    return {}


def build_reference(core, label: str, champ: dict, problems: list) -> dict:
    folder, expected = SUITES[label]
    tag = f"{label} reference"
    e5p = f"scoreboard/baselines/{REF}-e5-{label}.json"
    e5 = json.loads((ROOT / e5p).read_text())
    tdir = ROOT / RESCORE_DIR / label
    table = json.loads((tdir / "table.json").read_text())
    head = table.get("head") or {}
    src = ROOT / e5["run"]["summary"]
    if not src.exists() or core.rc.sha(src) != e5["summary_sha256"]:
        problems.append(f"{tag}: the e5 run summary is missing or differs from the published e5 rows")
    if (head.get("evaluator") != RELEASE or head.get("cap") != PRUNE_CAP or head.get("eval_status")
            or table.get("child_evaluator_differs") or head.get("what") != f"{REF_RUN} {folder}"):
        problems.append(f"{tag}: the re-score is not a clean {RELEASE} re-score of {REF_RUN} {folder}")
    names = git("diff", "--name-only", RELEASE_COMMIT, str(head.get("head")), "--", "eval")
    if names is None or [n for n in names.splitlines() if n not in P1_FILES]:
        problems.append(f"{tag}: eval/ at the re-score differs from {RELEASE_COMMIT} outside the placement files")
    trow = {r["board"]: r for r in table["rows"]}
    if len(trow) != expected or sorted(trow) != sorted(b["board"] for b in e5["boards"]):
        problems.append(f"{tag}: {len(trow)} re-scored rows, expected the {expected} boards of the e5 rows")
    budget = (e5["meta"].get("budget") or {}).get("wall_s_per_board")
    boards, changed = [], []
    for b in e5["boards"]:
        t, child = trow.get(b["board"]) or {}, last_json(tdir / b["board"] / "child.log")
        ok = (t.get("exit") == 0 and not t.get("not_scored") and t.get("evaluator") == RELEASE
              and t.get("cap") == PRUNE_CAP and all((t.get("sha_ok") or {"x": False}).values())
              and child.get("input_sha256") == b["input_sha256"] and child.get("routed_sha256") == b["routed_sha256"]
              and isinstance(child.get("tiers"), dict) and child["tiers"].get("evaluator") == RELEASE)
        if not ok:
            problems.append(f"{tag}: {b['board']} was not re-scored from the e5 row's boards")
            continue
        same = bool(t.get("equal_stored")) and all(t["equal_stored"].values()) and t.get("other_diffs_vs_stored") == []
        tiers = dict(child["tiers"])
        detail = tiers.pop("detail", None) or {}
        tiers["input"], tiers["routed"] = b["tiers"].get("input"), b["tiers"].get("routed")  # the stored boards
        if not same:
            changed.append(b["board"])
            if not b.get("error"):
                problems.append(f"{tag}: {b['board']} was no error row under e5 and differs under the re-score")
        capped, capped_err = core.cap_flags(detail)
        err = detail.get("error") or ("error row" if core.is_error(b["status"], tiers) else None)
        boards.append(dict(b) | {"tiers": tiers, "detail": detail, "T0_ok": bool(core.ev(tiers)["T0"]), "error": err,
                                 "drc_capped": bool(capped), "t3_lower_bound": bool(capped_err),
                                 "capped_types": capped,
                                 "e5_row": {"equal": same, "T2": b["tiers"].get("T2_legal_completion"),
                                            "error": b.get("error")}})
    groups = {g: core.reference_group([b for b in boards if b["group"] == g], budget) for g in ("real", "synthetic")
              if any(b["group"] == g for b in boards)}
    agg = core.cmp.aggregate([{"board": b["board"], "tiers": b["tiers"] | {"detail": b["detail"]}}
                              for b in boards]) if boards else {}
    return {"id": f"{REF}-{RELEASE}-rescore-{label}",
            "status": f"{RELEASE} re-score of an e5 run's boards (no run under {RELEASE})",
            "published_as": ref_file(label), "reference_baseline": REF, "release": RELEASE,
            "release_commit": champ["release_commit"], "eval_tree": EVAL_TREE, "suite": label, "suite_folder": folder,
            "suite_sha256": e5["meta"].get("suite_sha256"), "n_runs": 1, "task": TASK, "generated_by": GENERATED_BY,
            "runs_note": f"ONE run of plain Freerouting 2.4.1, made under e5 ({REF_RUN}); no run under {RELEASE}. "
                         f"Each row is that run's stored input and routed board scored again with {RELEASE}'s "
                         "eval.metrics.tiers() (tiers_rescore.py: as eval/run_suite.py scores a row, on a copy); "
                         "runtime_s, cpu_s and candidate_info are the e5 run's. No spread, no clean flips and no "
                         "noise floor for the reference. No summary_sha256: there is no e6 run summary to rebuild.",
            "rescore": {"tool": f"scoreboard/tools/tiers_rescore.py --run {REF_RUN} --suite {folder} "
                                f"--expect-evaluator {RELEASE} --expect-cap {PRUNE_CAP}",
                        "table": f"{RESCORE_DIR}/{label}/table.json", "head": head.get("head"),
                        "evaluator": head.get("evaluator"), "prune_cap": head.get("cap"), "from_results": e5p,
                        "from_run": e5["run"]["summary"], "from_run_summary_sha256": e5["summary_sha256"],
                        "routed_under": {"evaluator": e5["meta"].get("evaluator"),
                                         "eval_commit": e5["meta"].get("eval_commit")},
                        "rows": len(boards), "rows_equal_to_the_e5_row": len(boards) - len(changed),
                        "rows_changed": changed, "wall_s": table.get("wall_s")},
            "routing_run": e5["run"], "routing_run_meta": e5["meta"], "aggregate": agg, "groups": groups,
            "drc_cap": core.cap_summary(boards), "boards": boards}


def champion_notes(label: str, c: dict, problems: list) -> list:
    notes = []
    if label == "dev-v2":
        hit = [b for b in c["boards"] if DEFECT_BOARD in b["board"]]
        if len(hit) != 1:
            problems.append(f"{label}: {len(hit)} boards named *{DEFECT_BOARD}*, expected 1")
        for b in hit:
            notes.append(f"{b['board']} (T2 by run {b['T2_by_run']}, T3 by run {b['T3_by_run']}, clean in "
                         f"{b['clean_runs']} of {c['n_runs']}): " + DEFECT_NOTE)
        notes.append(AA2_NOTE)
    return notes


def champions(res: dict, old: dict) -> dict:
    m = res["dev-v2"]["champion"]["meta"]
    first = old.get("evaluator") != RELEASE
    old_suites = old.get("suites") or {}
    before = old_suites if first else ((old.get("previous") or {}).get("suites") or {})
    suites = {}
    for label, d in res.items():
        c, r = d["champion"], d["reference"]
        e5_rows = f"scoreboard/baselines/{CHAMPION}-e5-{label}.json"
        suites[label] = {
            "suite": SUITES[label][0], "suite_sha256": c["suite_sha256"], "suite_role": c["meta"].get("suite_role"),
            "champion": CHAMPION,
            "champion_spec": f"router/candidates/fr-keepout.json at {ROUTER_COMMIT} (spec version {SPEC_VERSION})",
            "champion_router_commit": ROUTER_COMMIT, "champion_results": champ_file(label),
            "champion_results_sha256": d["champion_sha256"], "champion_runs": [x["summary"] for x in c["runs"]],
            "champion_runs_sha256": [x["summary_sha256"] for x in c["runs"]], "champion_evaluator": RELEASE,
            "champion_bar": "per board, T2 = the mean of its 3 A/A runs (program.md, New champion)",
            "champion_mean_T2": {g: x["mean_T2"] for g, x in c["groups"].items()},
            "noise": c["noise_file"], "noise_floor": d["floors"], "decided_by": DECIDED_BY,
            "reference_baseline": REF,
            "reference_spec": f"eval/baselines/freerouting.json at the e5 run's commit "
                              f"{str(r['rescore']['routed_under']['eval_commit'])[:7]} (no run under {RELEASE})",
            "reference_results": ref_file(label), "reference_results_sha256": d["reference_sha256"],
            "reference_evaluator": RELEASE, "reference_runs": 1, "reference_rescored_from": r["rescore"]["from_run"],
            "since": TODAY if first else (old_suites.get(label) or {}).get("since"),
            "note": "No champion_run: the bar is a 3-run mean (pairing: scoreboard/tools/bar_pairing.py, "
                    "verdict_rerun.py). No reference_run: the reference rows are an e6 re-score of the e5 run's "
                    "boards, not a run under e6, so report_candidate.py cannot rebuild a run summary from them. "
                    + ("dev-v2 promotes and decides line_gain" if label == "dev-v2" else "dev-v1 only guards")
                    + " (eval/PROTOCOL.md, suite roles)."}
        if c["notes"]:
            suites[label]["bar_notes"] = c["notes"]
        if (ROOT / e5_rows).exists():
            suites[label]["previous_rows"] = {"champion": CHAMPION, "champion_results": e5_rows,
                                              "champion_evaluator": "e5",
                                              "note": "the same router's e5 verdict run (one run): not the bar"}
        p = before.get(label) or {}
        if p:
            suites[label]["previous_champion"] = {k: p.get(k) for k in (
                "champion", "champion_router_commit", "champion_results", "champion_results_sha256",
                "champion_evaluator", "champion_mean_T2", "noise", "since")}
    if first:
        previous = {"evaluator": old.get("evaluator"), "release_commit": old.get("release_commit"),
                    "eval_tree": old.get("eval_tree"),
                    "champions_json_commit": git("log", "-1", "--format=%h", "--", "scoreboard/champions.json"),
                    "decided_by": old.get("decided_by"), "note": old.get("note"),
                    "superseded_note": "e5 results are never compared with e6 results (compare._SAME includes "
                                       "evaluator). With the e6 block the champion on dev-v2 and dev-v1 went from "
                                       "fr-keepout@v16 to fr-keepout@v21.",
                    "suites": {k: v for k, v in old_suites.items() if k in res}, "previous": old.get("previous")}
    else:
        previous = old.get("previous")
    out = {"evaluator": RELEASE, "release_commit": m.get("eval_commit"), "eval_tree": EVAL_TREE,
           "decided_by": f"eval/RELEASES e6 (release commit {RELEASE_COMMIT}; the placement scorer p1 beside it "
                         "leaves every e6 row as it is). " + DECIDED_BY,
           "note": "smoke-v1 is not touched: its entry still holds fr-keepout@v16's e3 champion rows and the e2 "
                   "reference (not comparable with e6 results); no smoke-v1 run of fr-keepout@v21 under e6 is "
                   "recorded here. Noise floors: scoreboard/noise/e6-dev-v2.json and e6-dev-v1.json. The dev-v2 bar "
                   "carries a known scorer defect on one board (suites.dev-v2.bar_notes).",
           "previous": previous, "default": old.get("default"), "suites": {}}
    for k in ["smoke-v1", *res]:
        if k in res:
            out["suites"][k] = suites[k]
        elif k in old_suites:
            out["suites"][k] = old_suites[k]
    return out


def f5(x):
    return "-" if x is None else f"{x:.5f}"


def names_of(x):
    return [y if isinstance(y, str) else (y.get("board") if isinstance(y, dict) else str(y)) for y in x] \
        if isinstance(x, list) else x


def report(res: dict, e5_beside: dict) -> str:
    L = ["# e6 bar of the champion fr-keepout@v21 and e6 reference rows (pcb-npg step 3, 2026-10-11)", "",
         f"Referee, evaluator e6 (release commit {RELEASE_COMMIT}). Built by scoreboard/tools/rows_e6.py from stored "
         "rows: nothing was routed. This step holds no verdict on any version, no promote decision and no "
         f"hidden-test run. {CHAMPION} (router {ROUTER_COMMIT}) is the champion by its e5 verdict (line_gain yes, "
         f"{V21_E5_REPORT}) and the hidden test's yes (promote-fr-keepout-v21, not-worse).", "",
         "## Bar: group means and clean counts", "",
         "| suite, group | boards | bar = mean T2 of 3 runs | run means | noise floor | clean per run | clean in all 3 "
         "| noisy boards | T0 failures | error rows | shorts (worst run) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for label, d in res.items():
        for g, c in d["champion"]["groups"].items():
            ng = d["noise_groups"][g]
            nz = names_of(ng.get("noisy_boards"))
            L.append(f"| {label}, {g} | {c['n_boards']} | {f5(c['mean_T2'])} | "
                     f"{', '.join(f5(x) for x in c['run_means_T2'])} | {ng.get('noise_floor')} | "
                     f"{', '.join(str(n) for n in c['clean_by_run'])} | {c['clean_in_all_runs']} | "
                     f"{len(nz) if isinstance(nz, list) else nz} | {c['T0_failures']} | {len(c['error_boards'])} | "
                     f"{c['T1_shorts_total_worst']} |")
    nz = names_of(res["dev-v2"]["noise_groups"]["real"].get("noisy_boards"))
    L += ["", f"Noisy boards on dev-v2 (scoreboard/noise/e6-dev-v2.json): {', '.join(nz) if isinstance(nz, list) else nz}.",
          "", f"Beside, another procedure and another evaluator, shown and not compared: {CHAMPION}'s published e5 "
          f"rows (ONE e5 run; scoreboard/baselines/{CHAMPION}-e5-<suite>.json) have dev-v2 real mean T2 "
          f"{e5_beside.get('dev-v2')} and dev-v1 real {e5_beside.get('dev-v1 real')}; its e5 verdict "
          f"({V21_E5_REPORT}) read that run plus one re-run of the boards that changed.", "",
          "## Notes that go with the bar", ""]
    L += [f"- {n}" for n in res["dev-v2"]["champion"]["notes"]]
    L += ["", "## Reference: plain Freerouting 2.4.1, e6 re-score of its e5 run (no run under e6)", "",
          "| suite, group | boards | mean T2 under e6 | clean | T0 failures | shorts | e5 rows: mean T2 | e5 clean "
          "| rows changed by the re-score |", "|---|---|---|---|---|---|---|---|---|"]
    for label, d in res.items():
        r = d["reference"]
        for g, x in r["groups"].items():
            o = d["reference_e5_groups"][g]
            ch = [b for b in r["rescore"]["rows_changed"] if core_group(b) == g]
            L.append(f"| {label}, {g} | {x['n_boards']} | {f5(x['mean_T2'])} | {x['clean']} | {len(x['T0_failures'])} "
                     f"| {x['T1_shorts_total']} on {len(x['boards_with_shorts'])} boards | {f5(o['mean_T2'])} | "
                     f"{o['clean']} | {len(ch)} |")
    for label, d in res.items():
        r = d["reference"]
        for b in r["boards"]:
            if not b["e5_row"]["equal"]:
                t = b["tiers"]
                L.append(f"- {label} {b['board']}: e5 row '{b['e5_row']['error']}' (T2 counted 0); under e6 T2 "
                         f"{f5(t.get('T2_legal_completion'))}, shorts {t.get('T1_shorts')}, T3 {t.get('T3_drc_errors')}"
                         f", prune rounds {b['detail'].get('prune_rounds')}, error {b['error']}.")
        a = d["ahead"]
        L.append(f"- {label}: the reference is ahead of the bar on {len(a['ahead'])} boards "
                 f"{[x['board'] for x in a['ahead']] or ''} and behind on {a['champion_ahead_by_the_same_rule']} (rule: "
                 "difference above max(0.03, 3 x the champion's spread); one run against a 3-run mean: a lead, not "
                 "a verdict).")
    L += ["", "## Time cap and DRC report cap", ""]
    for label, d in res.items():
        c, cap = d["champion"]["aggregate"], d["champion"]["drc_cap"]
        L.append(f"- {label}, champion: boards at or over 300 s per run "
                 f"{[len(x) for x in c['boards_at_or_over_budget_by_run']]}, censored {len(c['censored_boards'])}; "
                 f"kicad-cli's cap (199 per type, 499 for clearance) reached on {cap['drc_capped_boards']} boards "
                 f"{cap['boards_per_capped_type']}; T3 is a lower bound on {len(cap['t3_lower_bound_boards'])} "
                 f"{cap['t3_lower_bound_boards'] or ''}; unconnected, short, clearance or crossing capped: "
                 f"{cap['t1_t2_types_capped'] or 'none'}.")
    L += ["", "## Checks that passed before publishing", "",
          "- Every champion run: evaluator e6 at cce1b7c, publish.status e6, canary gate complete, job record done "
          "with rc 0, router f5d8428, row count, eval.compare.aggregate of the rows equal to the stored aggregate.",
          "- Bar rows equal scoreboard/noise/e6-<suite>.json board by board (T2 per run, mean, spread, clean).",
          "- Group means recomputed from the three runs' rows equal the noise file's to 5 decimals: "
          + ", ".join(f"{label} {g} {f5(c['mean_of_run_means_T2'])}" for label, d in res.items()
                      for g, c in d["champion"]["groups"].items()) + ".",
          "- Reference: each re-scored pair has the e5 row's input and routed sha256; the re-score ran with a clean "
          "eval/ that differs from cce1b7c only in the placement scorer's files; rows equal to their e5 row: "
          + ", ".join(f"{label} {d['reference']['rescore']['rows_equal_to_the_e5_row']} of "
                      f"{d['reference']['rescore']['rows']}" for label, d in res.items())
          + "; a row may differ only where e5 had an error row.", "", "## Files", ""]
    for label in res:
        L.append(f"- {champ_file(label)}, {ref_file(label)}")
    L += ["- scoreboard/champions.json: evaluator e6; dev-v2 and dev-v1 name fr-keepout@v21 with these files; the e5 "
          "block is under previous; smoke-v1 is not touched (fr-keepout@v16's e3 rows).", ""]
    return "\n".join(L)


def core_group(board: str) -> str:
    return "synthetic" if board.startswith("synth-") else "real"


def e5_beside() -> dict:
    """v21's e5 group means as its e5 report states them (shown beside, never compared)."""
    out = {}
    for label in SUITES:
        p = ROOT / f"scoreboard/baselines/{CHAMPION}-e5-{label}.json"
        if p.exists():
            d = json.loads(p.read_text())
            rows = [b for b in d.get("boards", []) if core_group(b["board"]) == "real"]
            if rows:
                key = label if label == "dev-v2" else f"{label} real"
                out[key] = f5(sum(float(b["tiers"].get("T2_legal_completion") or 0.0) for b in rows) / len(rows))
    return out


def main() -> int:
    check = "--check" in sys.argv[1:]
    core = load_core()
    problems: list = []
    records = [(f"{RECORD_DIR}/{f}", r) for f in RECORDS
               for r in json.loads((ROOT / RECORD_DIR / f).read_text()).get("runs", [])]
    if subprocess.run(["git", "diff", "--quiet", RELEASE_COMMIT, "--", *RELEASE_FILES], cwd=ROOT).returncode != 0:
        problems.append(f"{RELEASE_FILES} differ from the release commit {RELEASE_COMMIT} (or git failed)")
    v21 = json.loads((ROOT / V21_E5_REPORT).read_text())
    if v21.get("hidden_test") != HIDDEN_TEST or (v21.get("line_gain") or {}).get("verdict") != "yes":
        problems.append(f"{V21_E5_REPORT}: line_gain or hidden_test is not the yes that decided the promotion")
    res = {}
    for label in SUITES:
        c = core.build_champion(label, records, problems)
        c["task"], c["generated_by"] = TASK, GENERATED_BY
        c["notes"] = champion_notes(label, c, problems)
        r = build_reference(core, label, c, problems)
        if sorted(b["board"] for b in c["boards"]) != sorted(b["board"] for b in r["boards"]) \
                or c["suite_sha256"] != r["suite_sha256"]:
            problems.append(f"{label}: champion and reference boards or suite differ")
            continue
        noise = json.loads((ROOT / c["noise_file"]).read_text())
        e5 = json.loads((ROOT / f"scoreboard/baselines/{REF}-e5-{label}.json").read_text())
        ct, rt = json.dumps(c, indent=1) + "\n", json.dumps(r, indent=1) + "\n"
        res[label] = {"champion": c, "reference": r, "ahead": core.baseline_ahead(c, r), "champion_text": ct,
                      "champion_sha256": core.sha_text(ct), "reference_text": rt, "reference_sha256": core.sha_text(rt),
                      "noise_groups": noise["groups"], "reference_e5_groups": e5["groups"],
                      "floors": {g: x.get("noise_floor") for g, x in noise["groups"].items()}}
    short = {"problems": problems[:10], "n_problems": len(problems), "written": []}
    for label, d in res.items():
        short[label] = {"bar": {g: [x["mean_T2"], x["run_means_T2"], x["clean_by_run"], x["clean_in_all_runs"],
                                    x["T0_failures"], len(x["error_boards"])]
                                for g, x in d["champion"]["groups"].items()},
                        "reference_e6_rescore": {g: [x["mean_T2"], x["clean"], len(x["T0_failures"]),
                                                     x["T1_shorts_total"], len(x["errors"])]
                                                 for g, x in d["reference"]["groups"].items()},
                        "reference_rows_changed": d["reference"]["rescore"]["rows_changed"],
                        "reference_ahead": len(d["ahead"]["ahead"])}
    if not problems and not check:
        for label, d in res.items():
            (ROOT / champ_file(label)).write_text(d["champion_text"])
            (ROOT / ref_file(label)).write_text(d["reference_text"])
            short["written"] += [champ_file(label), ref_file(label)]
        cj = ROOT / "scoreboard/champions.json"
        cj.write_text(json.dumps(champions(res, json.loads(cj.read_text())), indent=1) + "\n")
        (ROOT / REPORT).write_text(report(res, e5_beside()))
        (ROOT / DETAILS).write_text(json.dumps({label: {"ahead": d["ahead"], "champion_groups": d["champion"]["groups"],
                                                        "reference_groups": d["reference"]["groups"],
                                                        "rescore": d["reference"]["rescore"]}
                                                for label, d in res.items()}, indent=1) + "\n")
        short["written"] += ["scoreboard/champions.json", REPORT, DETAILS]
    print(json.dumps(short))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
