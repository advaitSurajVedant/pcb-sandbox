#!/usr/bin/env python3
"""e7 bar of the champion fr-keepout@v21, e7 reference rows and the e7 block of champions.json (pcb-cead; release
e7 step 3; program.md "Plateau and pivot rules": New champion).

usage: uv run python scoreboard/tools/rows_e7.py [--check]      (--check writes nothing)

A twin of scoreboard/tools/rows_e6.py: the row source and the release label change, nothing else (bead rule R1).
Champion   the three composed runs runs/eval/fr-keepout@v21-e7-c{1,2,3}/{dev-v2,dev} that compose_e7.py writes
           (rule: runs/referee/e7-rescore/PLAN.md lines 22-39). Per board the bar is the mean T2 of its 3 runs. The
           row arithmetic is scoreboard/tools/rows_e5.py, loaded as a private copy under the e7 names.
Reference  plain Freerouting 2.4.1 has no run under e7: as under e6, the boards of its one e5 run
           (runs/eval/freerouting-2.4.1-e5-aa1) scored again, now with e7's eval.metrics.tiers(), by
           runs/referee/e7-rescore/run_call.py (tables under RESCORE_DIR, labels REF_LABELS). A row is taken only if
           both hashes are the e5 row's (bead rule R4). The files say "re-score".
Section "e6 to e7": per suite and run, the stored boards whose tier vector under e7 differs from their stored e6
row (the same routed board under both scorers), beside the boards the pad-model request named.

Checks (any failure: nothing is written, exit 1): those of rows_e5.build_champion and read_run on the composed runs
(CHECKS_REPLACED of noise_e7.py says which of them cannot fail there and what stands in), rows = the noise file
board by board, group means = the noise file's to 5 decimals and EXPECTED; eval/compare.py and
eval/baselines/publish.py equal to the release commit; every reference row witnessed (ref_row_ok); the v21 e5
report still holds line_gain yes and the hidden test's yes. Prints one JSON line.

Writes scoreboard/baselines/fr-keepout-v21-e7-{dev-v2,dev-v1}.json, freerouting-2.4.1-e7-{dev-v2,dev-v1}.json,
scoreboard/champions.json (e7 block; the e6 block moves under "previous"; smoke-v1 is not touched), REPORT and
REPORT_JSON. A second run writes the same bytes.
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
import compose_e7  # noqa: E402
import noise_e7  # noqa: E402

RELEASE = "e7"
RELEASE_COMMIT = "fdd5eef"
EVAL_TREE = "fdd5eef"
PRUNE_CAP = 200
CHAMPION = "fr-keepout@v21"
SPEC_VERSION = 21
ROUTER_COMMIT = "f5d8428"
CH_RUNS = ["fr-keepout@v21-e7-c1", "fr-keepout@v21-e7-c2", "fr-keepout@v21-e7-c3"]
STORED_RUNS = ["fr-keepout@v21-e6-aa1", "fr-keepout@v21-e6-aa2", "fr-keepout@v21-e6-aa3"]
REF = "freerouting-2.4.1"
REF_RUN = "freerouting-2.4.1-e5-aa1"  # an e5 run: its boards are scored again, it is never called an e7 run
SUITES = {"dev-v2": ("dev-v2", 56), "dev-v1": ("dev", 97)}  # label -> (run_suite folder, expected rows)
RECORD_DIR = "runs/referee/e7-step3"
RECORDS = ["composed-record.json"]
RESCORE_DIR = "runs/referee/e7-rescore/out"
PAIRS_DIR = "runs/referee/e7-rescore/pairs"
REF_LABELS = {"dev-v2": [f"{REF_RUN}-dev-v2"], "dev-v1": [f"{REF_RUN}-dev-part1of2", f"{REF_RUN}-dev-part2of2"]}
REPORT = "scoreboard/reports/2026-10-11-e7-bar-and-floor.md"
REPORT_JSON = "scoreboard/reports/2026-10-11-e7-bar-and-floor.json"
TASK = "pcb-cead"
GENERATED_BY = "scoreboard/tools/rows_e7.py (rows: compose_e7.py; row arithmetic: scoreboard/tools/rows_e5.py)"
TODAY = "2026-10-11"
# mean of the run means in scoreboard/noise/e7-<suite>.json, 5 decimals
EXPECTED = {("dev-v2", "real"): 0.95123, ("dev-v1", "real"): 0.98287, ("dev-v1", "synthetic"): 1.0}
RELEASE_FILES = ["eval/compare.py", "eval/baselines/publish.py"]
ALLOWED_EVAL_DIFF = {"eval/RELEASES"}
V21_E5_REPORT = "scoreboard/reports/2026-10-10-fr-keepout-v21-e5.json"
HIDDEN_TEST = {"decision": "promote-fr-keepout-v21", "need": "not-worse", "answer": "yes"}
RFC = "comms/rfc/2026-10-11-pad-model-drill-offset.md"
# boards with an offset pad, as the pad-model request names them (dev-v1 has none)
NAMED = {"dev-v2": ["pcbench__prog-cc-100mA_prog-cc-100mA", "pcbench__badge2016_Badge_init"], "dev-v1": []}
CMP_KEYS = ("T0_integrity_ok", "T1_shorts", "T2_legal_completion", "T3_drc_errors", "T4_constraint_violations",
            "T5_wl_ratio", "T5_vias", "clean_pass", "flags")
COMPOSED_NOTE = ("the 3 runs are composed (compose_e7.py): on dev-v2 the 2 boards with an offset pad have fresh "
                 "routes under e7 and the other 54 rows are the stored e6 A/A boards scored again; on dev-v1 all 97 "
                 "rows are stored boards scored again (letter A of the pad-model request).")
AA2_NOTE = ("a load window lies inside the routing of stored run aa2 on dev-v2 (scoreboard/noise/e6-dev-v2.json and "
            "e7-dev-v2.json load_window; pcb-y6d): a cost of the load is neither shown nor ruled out; composed run 2 "
            "carries that routing and stays in the floor and in the bar (as under e6).")
REF_CHECK_REPLACED = ("Reference rows, 'only a row that was an error row under e5 may differ from its e5 row': an e6 "
                      "fact (e6 changed the prune cap only). Under e7 the pad model may move any board with an offset "
                      "pad, so the rows that differ from their e6 row are listed in section 'e6 to e7' and are not a "
                      "stop.")
DECIDED_BY = ("promote of fr-keepout@v21 over fr-keepout@v16, decided under e5: line_gain yes against the e5 bar "
              f"({V21_E5_REPORT}, pcb-pfo) and the hidden test's yes (hidden_test: decision promote-fr-keepout-v21, "
              "need not-worse, answer yes; pcb-t4e). Rows under e7: three composed runs of fr-keepout@v21 (pcb-cead; "
              "letter A of the pad-model request). pcb-cead holds no verdict and no hidden-test run.")


def champ_file(label):
    return f"scoreboard/baselines/fr-keepout-v21-{RELEASE}-{label}.json"


def ref_file(label):
    return f"scoreboard/baselines/{REF}-{RELEASE}-{label}.json"


def load_core():
    """A private copy of rows_e5.py with the e7 names (as rows_e6.load_core does with the e6 names)."""
    spec = importlib.util.spec_from_file_location("_rows_core_e7", Path(__file__).with_name("rows_e5.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.ROOT, m.HERE, m.RELEASE, m.RELEASE_COMMIT, m.EVAL_TREE = ROOT, ROOT / RECORD_DIR, RELEASE, RELEASE_COMMIT, EVAL_TREE
    m.CHAMPION, m.ROUTER_COMMIT, m.CH_RUNS, m.SUITES = CHAMPION, ROUTER_COMMIT, list(CH_RUNS), dict(SUITES)
    m.EXPECTED, m.TODAY, m.champ_file, m.ref_file = dict(EXPECTED), TODAY, champ_file, ref_file
    return m


def git(*args):
    p = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else None


def diff_keys(a, b) -> list:
    """The tier keys on which two tier vectors differ (CMP_KEYS: T0 to T5 without the runtime, clean, flags)."""
    a, b = a or {}, b or {}
    return [k for k in CMP_KEYS if a.get(k) != b.get(k)]


def ref_row_ok(t: dict, child: dict, b: dict) -> bool:
    """Witness of one reference row: scored (exit 0) by e7 at cap 200, three sha_ok flags, the e5 row's hashes."""
    sha = t.get("sha_ok") or {}
    return bool(t.get("exit") == 0 and not t.get("not_scored") and t.get("evaluator") == RELEASE
                and t.get("cap") == PRUNE_CAP and len(sha) == 3 and all(v is True for v in sha.values())
                and t.get("run") == REF_RUN and child.get("input_sha256") == b.get("input_sha256")
                and child.get("routed_sha256") == b.get("routed_sha256") and b.get("routed_sha256")
                and isinstance(child.get("tiers"), dict) and child["tiers"].get("evaluator") == RELEASE)


def build_reference(core, label: str, champ: dict, problems: list) -> dict:
    folder, expected = SUITES[label]
    tag = f"{label} reference"
    e5p, e6p = f"scoreboard/baselines/{REF}-e5-{label}.json", f"scoreboard/baselines/{REF}-e6-{label}.json"
    e5 = json.loads((ROOT / e5p).read_text())
    e6 = {b["board"]: b for b in json.loads((ROOT / e6p).read_text())["boards"]}
    src = ROOT / e5["run"]["summary"]
    if not src.exists() or core.rc.sha(src) != e5["summary_sha256"]:
        problems.append(f"{tag}: the e5 run summary is missing or differs from the published e5 rows")
    trow, heads, wall = {}, set(), 0.0
    for lab in REF_LABELS[label]:
        tdir = ROOT / RESCORE_DIR / lab
        table = json.loads((tdir / "table.json").read_text())
        head = table.get("head") or {}
        heads.add(str(head.get("head")))
        wall += float(table.get("wall_s") or 0.0)
        if (head.get("evaluator") != RELEASE or head.get("cap") != PRUNE_CAP or head.get("eval_status")
                or table.get("child_evaluator_differs") or head.get("what") != f"{PAIRS_DIR}/{lab}.json"):
            problems.append(f"{tag}: {lab} is not a clean {RELEASE} re-score of its pairs file")
        names = git("diff", "--name-only", RELEASE_COMMIT, str(head.get("head")), "--", "eval")
        if names is None or set(names.split()) - ALLOWED_EVAL_DIFF:
            problems.append(f"{tag}: eval/ at the re-score differs from {RELEASE_COMMIT} outside {ALLOWED_EVAL_DIFF}")
        for r in table["rows"]:
            if r["board"] in trow:
                problems.append(f"{tag}: two re-scored rows for {r['board']}")
            trow[r["board"]] = (r, tdir)
    if len(trow) != expected or sorted(trow) != sorted(b["board"] for b in e5["boards"]):
        problems.append(f"{tag}: {len(trow)} re-scored rows, expected the {expected} boards of the e5 rows")
    budget = (e5["meta"].get("budget") or {}).get("wall_s_per_board")
    boards, changed_e5, changed_e6 = [], [], []
    for b in e5["boards"]:
        t, tdir = trow.get(b["board"]) or ({}, None)
        child = compose_e7.last_json(tdir / t["name"] / "child.log") if tdir else {}
        if not ref_row_ok(t, child, b):
            problems.append(f"{tag}: {b['board']} was not scored again from the e5 row's boards")
            continue
        same = bool(t.get("equal_stored")) and all(t["equal_stored"].values()) and t.get("other_diffs_vs_stored") == []
        tiers = dict(child["tiers"])
        detail = tiers.pop("detail", None) or {}
        tiers["input"], tiers["routed"] = b["tiers"].get("input"), b["tiers"].get("routed")  # the stored boards
        old = (e6.get(b["board"]) or {}).get("tiers")
        moved = diff_keys(old, tiers) if old is not None else ["no e6 row"]
        if not same:
            changed_e5.append(b["board"])
        if moved:
            changed_e6.append({"board": b["board"], "keys": moved,
                               "e6": {k: (old or {}).get(k) for k in moved if k != "no e6 row"},
                               "e7": {k: tiers.get(k) for k in moved if k != "no e6 row"}})
        capped, capped_err = core.cap_flags(detail)
        err = detail.get("error") or ("error row" if core.is_error(b["status"], tiers) else None)
        boards.append(dict(b) | {"tiers": tiers, "detail": detail, "T0_ok": bool(core.ev(tiers)["T0"]), "error": err,
                                 "drc_capped": bool(capped), "t3_lower_bound": bool(capped_err),
                                 "capped_types": capped,
                                 "e5_row": {"equal": same, "T2": b["tiers"].get("T2_legal_completion"),
                                            "error": b.get("error")},
                                 "e6_row": {"equal": not moved, "keys_that_differ": moved}})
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
                         "noise floor for the reference. No summary_sha256: there is no e7 run summary to rebuild.",
            "rescore": {"tool": "runs/referee/e7-rescore/run_call.py <label> (scoreboard/tools/tiers_rescore.py "
                                f"--pairs ... --expect-evaluator {RELEASE} --expect-cap {PRUNE_CAP})",
                        "tables": [f"{RESCORE_DIR}/{lab}/table.json" for lab in REF_LABELS[label]],
                        "head": sorted(heads), "evaluator": RELEASE, "prune_cap": PRUNE_CAP, "from_results": e5p,
                        "from_run": e5["run"]["summary"], "from_run_summary_sha256": e5["summary_sha256"],
                        "routed_under": {"evaluator": e5["meta"].get("evaluator"),
                                         "eval_commit": e5["meta"].get("eval_commit")},
                        "rows": len(boards), "rows_equal_to_the_e5_row": len(boards) - len(changed_e5),
                        "rows_changed": changed_e5, "rows_that_differ_from_the_e6_row": changed_e6,
                        "wall_s": round(wall, 1)},
            "routing_run": e5["run"], "routing_run_meta": e5["meta"], "aggregate": agg, "groups": groups,
            "drc_cap": core.cap_summary(boards), "boards": boards}


PLACE_RECORD = "runs/referee/e7-step3/place-composed-record.json"
PLACE_NAMED = ["PWRmeter_PWMeter"]  # the place-v1 board the pad-model request named


def place_e6_to_e7(root=None):
    """place-v1 (pcb-cead step 2): per composed e7 run the rows whose tier vector differs from the stored e6 row.
    None until scoreboard/tools/compose_place_e7.py has written its record."""
    p = (root or ROOT) / PLACE_RECORD
    if not p.exists():
        return None
    runs = [{"run": r["id"], "stored_run": r["stored"], "rows": r["rows"], "scored_again": r["rows_scored_again"],
             "rows_that_differ": len(r["tier_vector_differs_from_stored"]),
             "boards": sorted(r["tier_vector_differs_from_stored"]),
             "not_named_by_the_request": sorted(b for b in r["tier_vector_differs_from_stored"]
                                                if b not in PLACE_NAMED)}
            for r in json.loads(p.read_text())["runs"]]
    return {"record": PLACE_RECORD, "named_by_the_request": PLACE_NAMED, "runs": runs}


def e6_to_e7(label: str, problems: list) -> dict:
    """Per run: the stored boards whose e7 tier vector differs from their stored e6 row (same routed board)."""
    folder = SUITES[label][0]
    rows_map = json.loads((ROOT / compose_e7.ROWS_MAP).read_text())
    runs = []
    for n, run in enumerate(STORED_RUNS, 1):
        _, rows = compose_e7.read_run(ROOT / "runs/eval" / run / folder)
        res = compose_e7.rescored(run, folder, rows_map, problems)
        moved = []
        for r in rows:
            x = res.get(r["board"]) or {}
            keys = diff_keys(r.get("tiers"), x.get("tiers")) if x.get("ok") else ["not scored again"]
            if keys:
                moved.append({"board": r["board"], "keys": keys,
                              "e6": {k: (r.get("tiers") or {}).get(k) for k in keys if k in CMP_KEYS},
                              "e7": {k: (x.get("tiers") or {}).get(k) for k in keys if k in CMP_KEYS}})
        runs.append({"run": n, "stored_run": run, "rows": len(rows), "rows_that_differ": len(moved), "boards": moved,
                     "not_named_by_the_request": sorted(m["board"] for m in moved if m["board"] not in NAMED[label])})
    return {"named_by_the_request": NAMED[label], "compared": "the stored routed board under e6 (its stored row) and "
            "under e7 (scored again), on " + ", ".join(CMP_KEYS), "runs": runs,
            "note": "on dev-v2 the bar takes fresh routes on the 2 named boards; the stored boards of those 2 scored "
                    "again are shown here as a check beside and are not bar rows" if NAMED[label] else
                    "no board of this suite has an offset pad (the request's test b)"}


def champion_notes(label: str) -> list:
    return [COMPOSED_NOTE, AA2_NOTE] if label == "dev-v2" else [COMPOSED_NOTE]


def champions(res: dict, old: dict) -> dict:
    m = res["dev-v2"]["champion"]["meta"]
    first = old.get("evaluator") != RELEASE
    old_suites = old.get("suites") or {}
    before = old_suites if first else ((old.get("previous") or {}).get("suites") or {})
    suites = {}
    for label, d in res.items():
        c, r = d["champion"], d["reference"]
        e6_rows = f"scoreboard/baselines/fr-keepout-v21-e6-{label}.json"
        suites[label] = {
            "suite": SUITES[label][0], "suite_sha256": c["suite_sha256"], "suite_role": c["meta"].get("suite_role"),
            "champion": CHAMPION,
            "champion_spec": f"router/candidates/fr-keepout.json at {ROUTER_COMMIT} (spec version {SPEC_VERSION})",
            "champion_router_commit": ROUTER_COMMIT, "champion_results": champ_file(label),
            "champion_results_sha256": d["champion_sha256"], "champion_runs": [x["summary"] for x in c["runs"]],
            "champion_runs_sha256": [x["summary_sha256"] for x in c["runs"]], "champion_evaluator": RELEASE,
            "champion_bar": "per board, T2 = the mean of its 3 composed runs (program.md, New champion; composed by "
                            "letter A of the pad-model request)",
            "champion_mean_T2": {g: x["mean_T2"] for g, x in c["groups"].items()},
            "noise": c["noise_file"], "noise_floor": d["floors"], "decided_by": DECIDED_BY,
            "reference_baseline": REF,
            "reference_spec": f"eval/baselines/freerouting.json at the e5 run's commit "
                              f"{str(r['rescore']['routed_under']['eval_commit'])[:7]} (no run under {RELEASE})",
            "reference_results": ref_file(label), "reference_results_sha256": d["reference_sha256"],
            "reference_evaluator": RELEASE, "reference_runs": 1, "reference_rescored_from": r["rescore"]["from_run"],
            "since": TODAY if first else (old_suites.get(label) or {}).get("since"),
            "note": "No champion_run: the bar is a 3-run mean and the 3 runs are composed (runs/eval/"
                    "fr-keepout@v21-e7-c1..3: fresh rows on the 2 offset-pad boards of dev-v2, stored e6 A/A boards "
                    "scored again elsewhere). No reference_run: the reference rows are an e7 re-score of the e5 "
                    "run's boards, not a run under e7. "
                    + ("dev-v2 promotes and decides line_gain" if label == "dev-v2" else "dev-v1 only guards")
                    + " (eval/PROTOCOL.md, suite roles)."}
        suites[label]["bar_notes"] = c["notes"]
        if (ROOT / e6_rows).exists():
            suites[label]["previous_rows"] = {"champion": CHAMPION, "champion_results": e6_rows,
                                              "champion_evaluator": "e6",
                                              "note": "the same router's e6 bar (3 A/A runs): another release, "
                                                      "never compared with e7 rows"}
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
                    "superseded_note": "e6 results are never compared with e7 results (compare._SAME includes "
                                       "evaluator). The champion on dev-v2 and dev-v1 is the same router, "
                                       "fr-keepout@v21; the e7 block holds its rows under e7.",
                    "suites": {k: v for k, v in old_suites.items() if k in res}, "previous": old.get("previous")}
    else:
        previous = old.get("previous")
    out = {"evaluator": RELEASE, "release_commit": m.get("eval_commit"), "eval_tree": EVAL_TREE,
           "decided_by": f"eval/RELEASES e7 (release commit {RELEASE_COMMIT}: the pad model with drill offset; the "
                         "placement scorer p1 and the hidden-test path h1 stand beside it). " + DECIDED_BY,
           "note": "smoke-v1 is not touched: its entry still holds fr-keepout@v16's e3 champion rows and the e2 "
                   "reference (not comparable with e7 results); no smoke-v1 run of fr-keepout@v21 under e7 is "
                   "recorded here. Noise floors: scoreboard/noise/e7-dev-v2.json and e7-dev-v1.json. The bar's 3 "
                   "runs are composed (suites.<suite>.bar_notes).",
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


def core_group(board: str) -> str:
    return "synthetic" if board.startswith("synth-") else "real"


def report(res: dict) -> str:
    L = [f"# e7 floors, bar of the champion {CHAMPION} and reference rows ({TASK}; release e7 step 3, {TODAY})", "",
         f"Referee, evaluator e7 (release commit {RELEASE_COMMIT}). Built by scoreboard/tools/compose_e7.py, noise_e7.py "
         "and rows_e7.py from rows that existed before this step: no board was routed here. This step holds no "
         f"verdict on any version, no promote decision and no hidden-test run. {CHAMPION} (router {ROUTER_COMMIT}) is "
         f"the champion by its e5 verdict (line_gain yes, {V21_E5_REPORT}) and the hidden test's yes "
         "(promote-fr-keepout-v21, not-worse).", "", "## What these rows are", ""]
    L += [f"- {s}" for s in noise_e7.SAYS]
    L += ["", "## Checks replaced (rule R2 of the task)", ""]
    L += [f"- {s}" for s in noise_e7.CHECKS_REPLACED + [REF_CHECK_REPLACED]]
    L += ["", "## Floors and bar", "",
          "Floor = max(2.5 x SE, 0.005); SE = sqrt(2 x sum of the boards' T2 variances over the 3 runs) / n. Details "
          "and the noisy boards: scoreboard/reports/2026-10-11-e7-noise-floor.md.", "",
          "| suite, group | boards | bar = mean T2 of 3 runs | run means | SE | noise floor | clean per run | clean in "
          "all 3 | noisy boards | clean flips | T0 failures | error rows | shorts (worst run) |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for label, d in res.items():
        for g, c in d["champion"]["groups"].items():
            ng = d["noise_groups"][g]
            nz = names_of(ng.get("noisy_boards"))
            L.append(f"| {label}, {g} | {c['n_boards']} | {f5(c['mean_T2'])} | "
                     f"{', '.join(f5(x) for x in c['run_means_T2'])} | {ng.get('se_diff')} | {ng.get('noise_floor')} | "
                     f"{', '.join(str(n) for n in c['clean_by_run'])} | {c['clean_in_all_runs']} | "
                     f"{len(nz) if isinstance(nz, list) else nz} | {len(ng.get('clean_flip_boards') or [])} | "
                     f"{c['T0_failures']} | {len(c['error_boards'])} | {c['T1_shorts_total_worst']} |")
    nz = names_of(res["dev-v2"]["noise_groups"]["real"].get("noisy_boards"))
    L += ["", f"Noisy boards on dev-v2 (scoreboard/noise/e7-dev-v2.json): {', '.join(nz) if isinstance(nz, list) else nz}.",
          "", "Notes that go with the bar:", ""]
    L += [f"- {n}" for n in res["dev-v2"]["champion"]["notes"]]
    L += ["", "## Reference: plain Freerouting 2.4.1, e7 re-score of its e5 run (no run under e7)", "",
          "| suite, group | boards | mean T2 under e7 | clean | T0 failures | shorts | rows that differ from the e6 row "
          "|", "|---|---|---|---|---|---|---|"]
    for label, d in res.items():
        r = d["reference"]
        for g, x in r["groups"].items():
            ch = [b for b in r["rescore"]["rows_that_differ_from_the_e6_row"] if core_group(b["board"]) == g]
            L.append(f"| {label}, {g} | {x['n_boards']} | {f5(x['mean_T2'])} | {x['clean']} | {len(x['T0_failures'])} "
                     f"| {x['T1_shorts_total']} on {len(x['boards_with_shorts'])} boards | {len(ch)} |")
    for label, d in res.items():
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
    L += ["", "## e6 to e7", "",
          f"The same stored routed board under e6 (its stored row) and under e7 (scored again), compared on "
          f"{', '.join(CMP_KEYS)}. Boards the pad-model request ({RFC}) named: dev-v2 {', '.join(NAMED['dev-v2'])}; "
          "dev-v1 none.", "",
          "| suite | run (stored) | rows | rows that differ | boards | not named by the request |", "|---|---|---|---|---|---|"]
    for label, d in res.items():
        for x in d["e6_to_e7"]["runs"]:
            L.append(f"| {label} | {x['run']} ({x['stored_run']}) | {x['rows']} | {x['rows_that_differ']} | "
                     f"{', '.join(m['board'] for m in x['boards']) or '-'} | "
                     f"{', '.join(x['not_named_by_the_request']) or '-'} |")
    L.append("")
    for label, d in res.items():
        for x in d["e6_to_e7"]["runs"]:
            for m in x["boards"]:
                L.append(f"- {label} run {x['run']} {m['board']}: e6 {m['e6']} -> e7 {m['e7']}"
                         + ("" if m["board"] in NAMED[label] else " (NOT NAMED by the request: not explained here)"))
        ch = d["reference"]["rescore"]["rows_that_differ_from_the_e6_row"]
        L.append(f"- {label} reference: {len(ch)} rows differ from their e6 row"
                 + "".join(f"; {m['board']}: e6 {m['e6']} -> e7 {m['e7']}" for m in ch) + ".")
    L += ["- On dev-v2 the bar does not use the stored boards of the 2 named boards scored again: it takes their "
          "fresh routes (the rule). The lines above show those stored boards as a check beside."]
    pl = place_e6_to_e7()
    if pl:
        L += ["", "place-v1 (step 2 of pcb-cead: the stored p1 runs' boards scored again, composed by "
              "scoreboard/tools/compose_place_e7.py; compared on T0..T5, clean_pass and flags). The request named "
              f"{', '.join(pl['named_by_the_request'])} on place-v1 and predicted that no key moves there.", "",
              "| suite | run (stored) | rows | scored again | rows that differ | boards | not named by the request |",
              "|---|---|---|---|---|---|---|"]
        L += [f"| place-v1 | {x['run']} ({x['stored_run']}) | {x['rows']} | {x['scored_again']} | "
              f"{x['rows_that_differ']} | {', '.join(x['boards']) or '-'} | "
              f"{', '.join(x['not_named_by_the_request']) or '-'} |" for x in pl["runs"]]
        L += ["", "Rows not scored again on place-v1 are the grid's stored rows with no routed board (no placement, or a "
              "P0 failure): they have no tier vector to score and stay rows with T2 = 0 (the place-v1 rule).",
              "", "place-v1's floor, bar and line_gain reports under e7: scoreboard/reports/"
              "2026-10-11-place-v1-e7-noise.md, 2026-10-11-placement-v4-vs-grid-place-v1-e7.md, "
              "2026-10-11-joint-search-v2-place-v1-e7.md."]
    L += ["",
          "## Checks that passed before publishing", "",
          f"- Every composed run: evaluator e7 at {RELEASE_COMMIT}, publish.status e7, canary gate complete, router "
          f"{ROUTER_COMMIT}, row count; see 'Checks replaced' for what stands in for a job record and a stored "
          "aggregate.",
          "- Bar rows equal scoreboard/noise/e7-<suite>.json board by board (T2 per run, mean, spread, clean).",
          "- Group means recomputed from the three runs' rows equal the noise file's to 5 decimals: "
          + ", ".join(f"{label} {g} {f5(c['mean_of_run_means_T2'])}" for label, d in res.items()
                      for g, c in d["champion"]["groups"].items()) + ".",
          "- Reference: each pair scored again has the e5 row's input and routed sha256, exit 0, evaluator e7, cap 200 "
          f"and the three sha_ok flags; eval/ at the re-score differs from {RELEASE_COMMIT} in eval/RELEASES only.",
          "", "## Files", ""]
    for label in res:
        L.append(f"- {champ_file(label)}, {ref_file(label)}, scoreboard/noise/{RELEASE}-{label}.json")
    L += ["- scoreboard/champions.json: evaluator e7; dev-v2 and dev-v1 name fr-keepout@v21 with these files; the e6 "
          "block is under previous; smoke-v1 is not touched.",
          f"- {REPORT_JSON}: the numbers of this report.", ""]
    return "\n".join(L)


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
        c["notes"] = champion_notes(label)
        c["composed"] = [(ROOT / x["summary"]).exists() and json.loads((ROOT / x["summary"]).read_text())["meta"]
                         .get("composed") for x in c["runs"]]
        if not all(c["composed"]):
            problems.append(f"{label}: a champion run is not a composed run")
        r = build_reference(core, label, c, problems)
        if sorted(b["board"] for b in c["boards"]) != sorted(b["board"] for b in r["boards"]) \
                or c["suite_sha256"] != r["suite_sha256"]:
            problems.append(f"{label}: champion and reference boards or suite differ")
            continue
        noise = json.loads((ROOT / c["noise_file"]).read_text())
        ct, rt = json.dumps(c, indent=1) + "\n", json.dumps(r, indent=1) + "\n"
        res[label] = {"champion": c, "reference": r, "ahead": core.baseline_ahead(c, r), "champion_text": ct,
                      "champion_sha256": core.sha_text(ct), "reference_text": rt, "reference_sha256": core.sha_text(rt),
                      "noise_groups": noise["groups"], "e6_to_e7": e6_to_e7(label, problems),
                      "floors": {g: x.get("noise_floor") for g, x in noise["groups"].items()}}
    short = {"problems": problems[:10], "n_problems": len(problems), "written": []}
    for label, d in res.items():
        short[label] = {"bar": {g: [x["mean_T2"], x["clean_by_run"], x["clean_in_all_runs"], x["T0_failures"],
                                    len(x["error_boards"])] for g, x in d["champion"]["groups"].items()},
                        "floors": d["floors"],
                        "reference": {g: [x["mean_T2"], x["clean"]] for g, x in d["reference"]["groups"].items()},
                        "e6_to_e7_rows_that_differ": [x["rows_that_differ"] for x in d["e6_to_e7"]["runs"]],
                        "not_named": sorted({b for x in d["e6_to_e7"]["runs"] for b in x["not_named_by_the_request"]})}
    if not problems and not check:
        for label, d in res.items():
            (ROOT / champ_file(label)).write_text(d["champion_text"])
            (ROOT / ref_file(label)).write_text(d["reference_text"])
            short["written"] += [champ_file(label), ref_file(label)]
        cj = ROOT / "scoreboard/champions.json"
        cj.write_text(json.dumps(champions(res, json.loads(cj.read_text())), indent=1) + "\n")
        (ROOT / REPORT).write_text(report(res))
        (ROOT / REPORT_JSON).write_text(json.dumps({
            "task": TASK, "release": RELEASE, "release_commit": RELEASE_COMMIT, "champion": CHAMPION,
            "what": "floors, bar and reference rows under e7; no verdict, no hidden-test run",
            "says": noise_e7.SAYS, "checks_replaced": noise_e7.CHECKS_REPLACED + [REF_CHECK_REPLACED],
            "e6_to_e7_place_v1": place_e6_to_e7(),
            "suites": {label: {"floors": d["floors"], "noise_groups": d["noise_groups"],
                               "champion_groups": d["champion"]["groups"],
                               "reference_groups": d["reference"]["groups"], "ahead": d["ahead"],
                               "reference_rescore": d["reference"]["rescore"], "e6_to_e7": d["e6_to_e7"],
                               "files": [champ_file(label), ref_file(label), f"scoreboard/noise/{RELEASE}-{label}.json"]}
                       for label, d in res.items()}}, indent=1) + "\n")
        short["written"] += ["scoreboard/champions.json", REPORT, REPORT_JSON]
    print(json.dumps(short))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
