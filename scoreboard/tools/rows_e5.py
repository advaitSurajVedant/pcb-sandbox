"""e5 champion rows and e5 reference baseline rows, from stored runs only (pcb-2mc step 4).

Nothing is routed or re-scored: the script reads runs/eval/<id>/<suite>/summary.json (and cpu.json per board) of
  champion   fr-keepout@v16 (router 20c48ec): fr-keepout@v16-e5-aa1, -aa2, -aa3   (3 A/A runs)
  reference  plain Freerouting 2.4.1:          freerouting-2.4.1-e5-aa1           (ONE run)
on dev-v2 (56 real boards) and dev-v1 (folder dev: 7 real + 90 synthetic), all at release commit 55827e7 (e5).

Champion row, per board: T2 = mean of the uncensored runs (the bar to beat; program.md, New champion), T2_by_run,
T2_spread (sample sd, equal to the noise file's), clean_runs (0..3), T0_ok, T0_integrity_ok and T1_shorts = the worst
of the runs, T3_by_run, drc_capped (KiCad's report reached its cap of 199 per type, 499 for clearance, in some run)
and t3_lower_bound (a capped type is one the evaluator counts as an error). by_run keeps each run's tier vector.
Reference rows are eval/baselines/publish.py's rows of the one run (rebuildable: report_candidate.rebuild_summary_text)
plus group, censored, cpu_s, T0_ok, error, drc_capped, t3_lower_bound, capped_types.

T0_ok, clean and every group aggregate use the evaluator's own rules (eval/compare.board_value and aggregate, the
same code as at the release commit): a row flagged error or copy fails T0, an unmeasured T2 counts 0.

Checks (any failure: nothing is written, exit 1): eval/compare.py and eval/baselines/publish.py equal to the release
commit, evaluator, release commit, publish.status == e5, canary gate, job record, router commit, row counts, same
boards and inputs in every run, compare.aggregate of each run's rows equal to its stored summary aggregate, champion
rows equal to scoreboard/noise/e5-<suite>.json board by board, champion group means equal to the mean of the noise
file's run means to 5 decimals (EXPECTED), reference rebuild sha.

Usage: uv run python scoreboard/tools/rows_e5.py [--check]     (--check writes nothing)
Writes scoreboard/baselines/{fr-keepout-v16,freerouting-2.4.1}-e5-{dev-v2,dev-v1}.json, scoreboard/champions.json
(e5 block; the e3 block moves under "previous"), the report REPORT, details in runs/referee/e5-aa/rows_e5.out.json.
"""
from __future__ import annotations

import hashlib
import json
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import report_candidate as rc  # noqa: E402
from eval import compare as cmp  # noqa: E402
from eval.baselines import publish as pub  # noqa: E402

HERE = ROOT / "runs/referee/e5-aa"
RELEASE = "e5"
RELEASE_COMMIT = "55827e7"
EVAL_TREE = "716d345"
CHAMPION = "fr-keepout@v16"
ROUTER_COMMIT = "20c48ec"
CH_RUNS = ["fr-keepout@v16-e5-aa1", "fr-keepout@v16-e5-aa2", "fr-keepout@v16-e5-aa3"]
REF = "freerouting-2.4.1"
REF_RUN = "freerouting-2.4.1-e5-aa1"
SUITES = {"dev-v2": ("dev-v2", 56), "dev-v1": ("dev", 97)}  # label -> (run_suite folder, expected rows)
RECORDS = ["job1-record.json", "job2-record.json"]
REPORT = "scoreboard/reports/2026-10-10-e5-champion-rows.md"
DETAILS = "runs/referee/e5-aa/rows_e5.out.json"
EXPECTED = {("dev-v2", "real"): 0.93022, ("dev-v1", "real"): 0.92333, ("dev-v1", "synthetic"): 0.99947}
T12_TYPES = {"unconnected_items", "shorting_items", "clearance", "tracks_crossing"}
SAME = ("evaluator", "suite", "suite_version", "suite_sha256", "budget", "hardware", "kicad_version")
RELEASE_FILES = ["eval/compare.py", "eval/baselines/publish.py"]
TODAY = "2026-10-10"


def champ_file(label):
    return f"scoreboard/baselines/fr-keepout-v16-e5-{label}.json"


def ref_file(label):
    return f"scoreboard/baselines/freerouting-2.4.1-e5-{label}.json"


def r6(x):
    return None if x is None else round(x, 6)


def sha_text(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def group_of(board: str) -> str:
    return "synthetic" if board.startswith("synth-") else "real"


def t2_of(tiers) -> float:
    """A scored row without T2 (error row) counts 0, as in compare.aggregate and the noise file."""
    return float((tiers or {}).get("T2_legal_completion") or 0.0)


def ev(tiers) -> dict:
    """The evaluator's value of one row (eval/compare.board_value): T0 False when integrity failed or the row is
    flagged copy or error; clean excludes copies."""
    return cmp.board_value([tiers or {}])


def is_error(status, tiers) -> bool:
    return status != "ok" or "error" in ((tiers or {}).get("flags") or [])


def cap_flags(detail):
    capped = [str(c) for c in ((detail or {}).get("capped_types") or [])]
    err = (detail or {}).get("error_types") or {}
    return capped, [c for c in capped if c in err]


def worst_t0(vals):
    """False (failed) is worse than None (not measured) is worse than True."""
    if any(v is False for v in vals):
        return False
    return None if (not vals or any(v is None for v in vals)) else True


def worst_t1(vals):
    known = [v for v in vals if v is not None]
    return max(known) if known else None


def agg_of(rows: list, tiers_of) -> dict:
    return cmp.aggregate([{"board": r["board"], "tiers": tiers_of(r)} for r in rows]) if rows else {}


def n_clean(a: dict) -> int:
    return round((a.get("clean_pass_rate") or 0.0) * a.get("n", 0))


def champion_board(board: str, per: list) -> dict:
    """per: one dict per run {run, id, seed, status, censored, runtime_s, cpu_s, input_sha256, routed_sha256,
    tiers (no detail), capped_types, capped_error_types}. Censored runs are listed, never scored."""
    live = [p for p in per if not p["censored"]]
    t2 = [t2_of(p["tiers"]) for p in live]
    capped = sorted({c for p in per for c in p["capped_types"]})
    return {"board": board, "group": group_of(board), "input_sha256": per[0].get("input_sha256"),
            "T2": r6(statistics.fmean(t2)) if t2 else None,
            "T2_by_run": [None if p["censored"] else r6(t2_of(p["tiers"])) for p in per],
            "T2_spread": r6(statistics.stdev(t2)) if len(t2) >= 2 else None,
            "clean_runs": sum(1 for p in live if ev(p["tiers"])["clean"]),
            "clean_by_run": [None if p["censored"] else bool(ev(p["tiers"])["clean"]) for p in per],
            "T0_ok": all(ev(p["tiers"])["T0"] for p in live) if live else None,
            "T0_integrity_ok": worst_t0([p["tiers"].get("T0_integrity_ok") for p in live]),
            "T1_shorts": worst_t1([p["tiers"].get("T1_shorts") for p in live]),
            "T0_by_run": [p["tiers"].get("T0_integrity_ok") for p in per],
            "T1_by_run": [p["tiers"].get("T1_shorts") for p in per],
            "T3_by_run": [p["tiers"].get("T3_drc_errors") for p in per],
            "runtime_s_by_run": [p.get("runtime_s") for p in per], "cpu_s_by_run": [p.get("cpu_s") for p in per],
            "censored_runs": [p["run"] for p in per if p["censored"]],
            "error_runs": [p["run"] for p in live if is_error(p["status"], p["tiers"])],
            "drc_capped": bool(capped), "t3_lower_bound": any(p["capped_error_types"] for p in per),
            "capped_types": capped,
            "by_run": [{k: p.get(k) for k in ("run", "id", "seed", "status", "runtime_s", "routed_sha256", "tiers")}
                       for p in per]}


def champion_group(rows: list, n_runs: int, budget) -> dict:
    """Group numbers from the board rows. Per-run numbers use the boards with no censored run (as the noise file)."""
    full = [r for r in rows if not r["censored_runs"]]
    aggs = [agg_of(full, lambda r, k=k: r["by_run"][k]["tiers"]) for k in range(n_runs)] if full else []
    scored = [r for r in rows if r["T2"] is not None]
    return {"n_boards": len(rows),
            "mean_T2": r6(statistics.fmean(r["T2"] for r in scored)) if scored else None,
            "run_means_T2": [r6(a["mean_T2"]) for a in aggs],
            "mean_of_run_means_T2": r6(statistics.fmean(a["mean_T2"] for a in aggs)) if aggs else None,
            "clean_by_run": [n_clean(a) for a in aggs],
            "clean_in_all_runs": sum(1 for r in rows if r["clean_runs"] == n_runs and not r["censored_runs"]),
            "clean_in_some_runs": sum(1 for r in rows if 0 < r["clean_runs"] < n_runs),
            "clean_in_no_run": sum(1 for r in rows if r["clean_runs"] == 0),
            "T0_failures": sum(1 for r in rows if r["T0_ok"] is False),
            "T0_failures_by_run": [a["T0_failures"] for a in aggs],
            "T1_shorts_total_worst": sum((r["T1_shorts"] or 0) for r in rows),
            "T1_total_by_run": [a["total_T1"] for a in aggs],
            "mean_T3_by_run": [r6(a["mean_T3"]) for a in aggs],
            "censored_boards": [r["board"] for r in rows if r["censored_runs"]],
            "error_boards": [r["board"] for r in rows if r["error_runs"]],
            "boards_at_or_over_budget_by_run": [sorted(r["board"] for r in rows if budget and
                                                       (r["runtime_s_by_run"][k] or 0) >= budget)
                                                for k in range(n_runs)],
            "drc_capped_boards": sorted(r["board"] for r in rows if r["drc_capped"]),
            "t3_lower_bound_boards": sorted(r["board"] for r in rows if r["t3_lower_bound"])}


def reference_group(rows: list, budget) -> dict:
    live = [r for r in rows if not r["censored"]]
    a = agg_of(live, lambda r: r["tiers"])
    return {"n_boards": len(rows), "scored_boards": len(live), "mean_T2": r6(a.get("mean_T2")), "clean": n_clean(a),
            "T0_failures": sorted(r["board"] for r in live if not r["T0_ok"]),
            "T1_shorts_total": int(a.get("total_T1") or 0),
            "boards_with_shorts": sorted(r["board"] for r in live if (r["tiers"].get("T1_shorts") or 0) > 0),
            "T1_unmeasured": sorted(r["board"] for r in live if r["tiers"].get("T1_shorts") is None),
            "mean_T3": r6(a.get("mean_T3")), "T3_unmeasured": a.get("T3_unmeasured"),
            "censored_boards": sorted(r["board"] for r in rows if r["censored"]),
            "errors": {r["board"]: r["error"] for r in live if r["error"]},
            "boards_at_or_over_budget": sorted(r["board"] for r in rows if budget and (r["runtime_s"] or 0) >= budget),
            "drc_capped_boards": sorted(r["board"] for r in rows if r["drc_capped"]),
            "t3_lower_bound_boards": sorted(r["board"] for r in rows if r["t3_lower_bound"])}


def same_number(a, b) -> bool:
    return a == b or (isinstance(a, (int, float)) and isinstance(b, (int, float)) and abs(a - b) <= 1e-9)


def read_run(run_id: str, folder: str, expected: int, records: list, problems: list, router_commit: str) -> dict:
    rd = ROOT / "runs/eval" / run_id / folder
    tag = f"{run_id}/{folder}"
    sp = rd / "summary.json"
    s = json.loads(sp.read_text())
    meta = s["meta"]
    rec_file, rec = next(((f, r) for f, r in records if r.get("id") == run_id and r.get("suite") == folder),
                         (None, {}))
    if not rec:
        problems.append(f"{tag}: no job record")
    elif rec.get("status") != "done" or rec.get("rc") != 0 or rec.get("router_commit") != router_commit:
        problems.append(f"{tag}: record status {rec.get('status')} rc {rec.get('rc')} router {rec.get('router_commit')}")
    if meta.get("evaluator") != RELEASE or not str(meta.get("eval_commit", "")).startswith(RELEASE_COMMIT):
        problems.append(f"{tag}: evaluator {meta.get('evaluator')} at {meta.get('eval_commit')}")
    st = pub.status(meta)
    if st != RELEASE:
        problems.append(f"{tag}: status {st}")
    gate = meta.get("canary_gate") or {}
    if not gate or gate.get("flagged") != gate.get("total") or gate.get("false_positives"):
        problems.append(f"{tag}: canary gate {gate}")
    if meta.get("seeds") != [0]:
        problems.append(f"{tag}: seeds {meta.get('seeds')}")
    rows = {}
    for r in s["rows"]:
        if r["board"] in rows:
            problems.append(f"{tag}: two rows for {r['board']}")
        cp = rd / r["board"] / f"s{r['seed']}" / "cpu.json"
        cpu = json.loads(cp.read_text()) if cp.exists() else {}
        rows[r["board"]] = {"row": r, "cpu_s": cpu.get("cpu_s"), "affinity": cpu.get("affinity"),
                            "censored": r["status"] == "timeout" or cpu.get("status") == "started"}
    if len(rows) != expected:
        problems.append(f"{tag}: {len(rows)} rows, expected {expected}")
    agg = cmp.aggregate(s["rows"])
    if any(not same_number(v, s["aggregate"].get(k)) for k, v in agg.items()):
        problems.append(f"{tag}: compare.aggregate of the rows differs from the stored summary aggregate")
    return {"id": run_id, "folder": folder, "summary": str(sp.relative_to(ROOT)), "summary_sha256": rc.sha(sp),
            "meta": meta, "rec": rec, "rec_file": rec_file, "rows": rows, "aggregate": s["aggregate"]}


def run_record(k, r):
    rec, meta = r["rec"], r["meta"]
    return {"run": k, "id": r["id"], "summary": r["summary"], "summary_sha256": r["summary_sha256"],
            "job_record": r["rec_file"], "router_commit": rec.get("router_commit"), "started": meta.get("started"),
            "finished": meta.get("finished"), "wall_s": rec.get("wall_s"), "cpu_s": rec.get("cpu_s"),
            "load_start": rec.get("load_start"), "load_end": rec.get("load_end"),
            "affinity": sorted({x["affinity"] for x in r["rows"].values() if x["affinity"]}),
            "canary_gate": meta.get("canary_gate"), "aggregate": r["aggregate"]}


def cap_summary(rows: list) -> dict:
    per_type: dict = {}
    for r in rows:
        for t in r["capped_types"]:
            per_type[t] = per_type.get(t, 0) + 1
    return {"boards_per_capped_type": dict(sorted(per_type.items())),
            "drc_capped_boards": sum(1 for r in rows if r["drc_capped"]),
            "t3_lower_bound_boards": sorted(r["board"] for r in rows if r["t3_lower_bound"]),
            "t1_t2_types_capped": sorted(set(per_type) & T12_TYPES),
            "note": "kicad-cli lists at most 199 violations per type (499 for clearance); a capped type that the "
                    "evaluator counts as an error makes T3 a lower bound on that board"}


def build_champion(label: str, records: list, problems: list) -> dict:
    folder, expected = SUITES[label]
    noise = json.loads((ROOT / f"scoreboard/noise/{RELEASE}-{label}.json").read_text())
    runs = [read_run(rid, folder, expected, records, problems, ROUTER_COMMIT) for rid in CH_RUNS]
    m0 = runs[0]["meta"]
    names = sorted(runs[0]["rows"])
    for r in runs:
        if sorted(r["rows"]) != names:
            problems.append(f"{r['id']}/{folder}: boards differ from run 1")
        if any(r["meta"].get(k) != m0.get(k) for k in SAME):
            problems.append(f"{r['id']}/{folder}: meta differs from run 1 in one of {SAME}")
    if m0.get("suite_sha256") != noise.get("suite_sha256") or sorted(noise["boards"]) != names:
        problems.append(f"{label}: suite or boards differ from the noise file")
    budget = (m0.get("budget") or {}).get("wall_s_per_board")
    boards = []
    for b in names:
        per = []
        for k, r in enumerate(runs):
            x = r["rows"].get(b)
            if x is None:
                continue
            row = x["row"]
            t = dict(row.get("tiers") or {})
            capped, capped_err = cap_flags(t.pop("detail", None))
            t.pop("input", None)
            t.pop("routed", None)
            per.append({"run": k + 1, "id": r["id"], "seed": row["seed"], "status": row["status"],
                        "censored": x["censored"], "runtime_s": row.get("runtime_s"), "cpu_s": x["cpu_s"],
                        "input_sha256": row.get("input_sha256"), "routed_sha256": row.get("routed_sha256"),
                        "tiers": t, "capped_types": capped, "capped_error_types": capped_err})
        if len({p["input_sha256"] for p in per}) != 1 or len(per) != len(runs):
            problems.append(f"{label}: {b} input differs between runs or a run has no row")
            continue
        row = champion_board(b, per)
        nb = noise["boards"].get(b) or {}
        if (row["T2_by_run"], row["T2"], row["T2_spread"], row["clean_by_run"]) != (
                nb.get("T2_by_run"), nb.get("T2_mean"), nb.get("T2_spread"), nb.get("clean_by_run")):
            problems.append(f"{label}: {b} differs from the noise file")
        boards.append(row)
    groups = {}
    for g in ("real", "synthetic"):
        rows = [r for r in boards if r["group"] == g]
        if not rows:
            continue
        groups[g] = champion_group(rows, len(runs), budget)
        want = statistics.fmean(noise["groups"][g]["run_means_T2"])
        got = groups[g]["mean_of_run_means_T2"]
        if got is None or round(got, 5) != round(want, 5) or abs(got - want) > 1e-6 \
                or round(got, 5) != EXPECTED.get((label, g)):
            problems.append(f"{label} {g}: mean of run means {got}, noise file {want}, expected {EXPECTED.get((label, g))}")
    return {"id": f"{CHAMPION}-{RELEASE}-{label}", "status": RELEASE, "release": RELEASE,
            "release_commit": m0.get("eval_commit"), "eval_tree": EVAL_TREE, "suite": label, "suite_folder": folder,
            "suite_sha256": m0.get("suite_sha256"), "champion": CHAMPION, "router_commit": ROUTER_COMMIT,
            "n_runs": len(runs), "task": "pcb-2mc step 4", "generated_by": "scoreboard/tools/rows_e5.py",
            "bar_rule": "per board, T2 = the mean of its uncensored A/A runs: the bar to beat (program.md, Plateau "
                        "and pivot rules: New champion). T0_ok (the evaluator's board rule, eval/compare.board_value: "
                        "integrity ok and no copy or error flag), T0_integrity_ok and T1_shorts are the worst of the "
                        "runs; clean_runs counts the clean runs; T2_spread is the sample standard deviation (same as "
                        f"scoreboard/noise/{RELEASE}-{label}.json). Rows hold no single-run summary_sha256: the three "
                        "run summaries are listed under runs.",
            "noise_file": f"scoreboard/noise/{RELEASE}-{label}.json", "meta": m0,
            "runs": [run_record(k + 1, r) for k, r in enumerate(runs)], "groups": groups,
            "aggregate": champion_group(boards, len(runs), budget), "drc_cap": cap_summary(boards), "boards": boards}


def build_reference(label: str, records: list, problems: list) -> dict:
    folder, expected = SUITES[label]
    run = read_run(REF_RUN, folder, expected, records, problems, RELEASE_COMMIT)
    with tempfile.TemporaryDirectory() as td:
        d = json.loads(pub.publish(ROOT / run["summary"], out_dir=Path(td)).read_text())
    if d["status"] != RELEASE:
        problems.append(f"{REF_RUN}/{folder}: publish status {d['status']}")
    if sha_text(rc.rebuild_summary_text(d)) != d["summary_sha256"] or d["summary_sha256"] != run["summary_sha256"]:
        problems.append(f"{REF_RUN}/{folder}: the published rows do not rebuild the run summary")
    budget = (d["meta"].get("budget") or {}).get("wall_s_per_board")
    for b in d["boards"]:
        x = run["rows"][b["board"]]
        capped, capped_err = cap_flags(b.get("detail"))
        err = (b.get("detail") or {}).get("error") or ("error row" if is_error(b["status"], b["tiers"]) else None)
        b.update({"group": group_of(b["board"]), "censored": x["censored"], "cpu_s": x["cpu_s"],
                  "T0_ok": bool(ev(b["tiers"])["T0"]), "error": err,
                  "drc_capped": bool(capped), "t3_lower_bound": bool(capped_err), "capped_types": capped})
    groups = {g: reference_group([b for b in d["boards"] if b["group"] == g], budget) for g in ("real", "synthetic")
              if any(b["group"] == g for b in d["boards"])}
    d.update({"published_as": ref_file(label), "reference_baseline": REF, "release": RELEASE,
              "release_commit": d["meta"].get("eval_commit"), "eval_tree": EVAL_TREE, "suite": label,
              "suite_folder": folder, "n_runs": 1, "task": "pcb-2mc step 4",
              "generated_by": "scoreboard/tools/rows_e5.py",
              "runs_note": "ONE run (freerouting-2.4.1-e5-aa1): no spread, no clean flips and no noise floor for the "
                           "reference; a second e5 run of plain Freerouting 2.4.1 was dropped from job 2. The rows "
                           "are that run's rows as eval/baselines/publish.py writes them (summary_sha256 is the "
                           "run summary's), plus group, censored, cpu_s, T0_ok (eval/compare.board_value: integrity "
                           "ok and no copy or error flag), error, drc_capped, t3_lower_bound, capped_types.",
              "run": run_record(1, run), "groups": groups, "drc_cap": cap_summary(d["boards"])})
    return d


def baseline_ahead(champ: dict, ref: dict) -> dict:
    """Boards where the one reference run's T2 is above the champion bar by more than max(.03, 3 x spread)."""
    cb = {r["board"]: r for r in champ["boards"]}
    ahead, behind = [], 0
    for r in ref["boards"]:
        c = cb[r["board"]]
        if r["censored"] or c["T2"] is None:
            continue
        d = t2_of(r["tiers"]) - c["T2"]
        thr = max(0.03, 3 * (c["T2_spread"] or 0.0))
        t1 = r["tiers"].get("T1_shorts")
        if d > thr:
            ahead.append({"board": r["board"], "group": r["group"], "reference_T2": r6(t2_of(r["tiers"])),
                          "champion_T2": c["T2"], "diff": r6(d), "threshold": r6(thr),
                          "champion_spread": c["T2_spread"], "reference_T0_ok": r["T0_ok"], "reference_T1": t1,
                          "champion_T1": c["T1_shorts"], "reference_clean": bool(ev(r["tiers"])["clean"]),
                          "champion_clean_runs": c["clean_runs"],
                          "legal_order_ok": r["T0_ok"] and t1 is not None and t1 <= (c["T1_shorts"] or 0)})
        elif -d > thr:
            behind += 1
    ahead.sort(key=lambda a: (-a["diff"], a["board"]))
    return {"rule": "reference T2 - champion T2 (mean of 3) > max(0.03, 3 x the champion's spread on the board)",
            "ahead": ahead, "champion_ahead_by_the_same_rule": behind}


def f5(x):
    return "-" if x is None else f"{x:.5f}"


def report(res: dict) -> str:
    L = ["# e5 champion rows and reference baseline rows (pcb-2mc step 4, 2026-10-10)", "",
         f"Referee, evaluator e5 (release commit {RELEASE_COMMIT}, eval tree {EVAL_TREE}). Built by "
         "scoreboard/tools/rows_e5.py from stored rows only: nothing was routed or re-scored.", "",
         f"- Champion: {CHAMPION} (router {ROUTER_COMMIT}), runs {', '.join(CH_RUNS)}. Per board the bar is the mean T2 "
         "of its 3 runs.",
         f"- Reference baseline: plain Freerouting 2.4.1, run {REF_RUN}. ONE run: no spread and no floor of its own.",
         "- No promote decision, no line_gain verdict and no hidden-test run in this step. The champion does not change.",
         "", "## Group means and clean counts", "",
         "| suite, group | boards | champion mean T2 (bar) | champion run means | champion clean per run | clean in all 3 "
         "| reference T2 (1 run) | reference clean | reference T0 failures | reference shorts |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for label, d in res.items():
        for g, c in d["champion"]["groups"].items():
            r = d["reference"]["groups"][g]
            L.append(f"| {label}, {g} | {c['n_boards']} | {f5(c['mean_T2'])} | "
                     f"{', '.join(f5(m) for m in c['run_means_T2'])} | {', '.join(str(n) for n in c['clean_by_run'])} | "
                     f"{c['clean_in_all_runs']} | {f5(r['mean_T2'])} | {r['clean']} | {len(r['T0_failures'])} | "
                     f"{r['T1_shorts_total']} on {len(r['boards_with_shorts'])} boards |")
    L += ["", "Champion: T0 failures " + ", ".join(f"{label} {d['champion']['aggregate']['T0_failures']}"
                                                    for label, d in res.items())
          + "; shorts (worst of 3 runs) " + ", ".join(f"{label} {d['champion']['aggregate']['T1_shorts_total_worst']}"
                                                       for label, d in res.items())
          + "; error rows " + ", ".join(f"{label} {len(d['champion']['aggregate']['error_boards'])}"
                                        for label, d in res.items()) + ".",
          "T0 failures follow the evaluator's board rule (eval/compare.board_value): integrity failed, or the row is "
          "flagged copy or error. An error row has no T1, T2 or T3 and counts T2 = 0 in the mean."]
    for label, d in res.items():
        for g, x in d["reference"]["groups"].items():
            if x["T0_failures"] or x["boards_with_shorts"] or x["T1_unmeasured"] or x["errors"]:
                L.append(f"- Reference, {label} {g}: T0 failed on {x['T0_failures'] or 'none'}; shorts on "
                         f"{x['boards_with_shorts'] or 'none'}; T1 not measured on {x['T1_unmeasured'] or 'none'}; "
                         f"evaluator errors {x['errors'] or 'none'}.")
    L += ["", "## Boards where the reference is ahead of the champion", "",
          "Rule: reference T2 minus champion T2 (mean of 3) is more than max(0.03, 3 x the champion's spread on that "
          "board). One reference run against a 3-run mean: a lead for the builder, not a verdict.", ""]
    for label, d in res.items():
        a = d["ahead"]
        L.append(f"- {label}: {len(a['ahead'])} boards (the champion is ahead by the same rule on "
                 f"{a['champion_ahead_by_the_same_rule']}).")
        for x in a["ahead"]:
            L.append(f"  - {x['board']}: reference {f5(x['reference_T2'])}, champion {f5(x['champion_T2'])} "
                     f"(spread {f5(x['champion_spread'])}), diff {x['diff']:+.5f}, threshold {f5(x['threshold'])}; "
                     f"reference T0 ok {x['reference_T0_ok']}, shorts {x['reference_T1']}, clean "
                     f"{x['reference_clean']}; champion clean in {x['champion_clean_runs']} of 3"
                     + ("" if x["legal_order_ok"] else " (NOT ahead in the lexicographic order: T0 or shorts)") + ".")
    L += ["", "## Time cap (300 s per board)", ""]
    for label, d in res.items():
        c, r = d["champion"]["aggregate"], d["reference"]
        over = [b for g in r["groups"].values() for b in g["boards_at_or_over_budget"]]
        cens = [b for g in r["groups"].values() for b in g["censored_boards"]]
        L.append(f"- {label}: champion boards at or over 300 s per run "
                 f"{[len(x) for x in c['boards_at_or_over_budget_by_run']]}, censored {len(c['censored_boards'])}; "
                 f"reference at or over 300 s {len(over)} {over or ''}, censored {len(cens)} {cens or ''}.")
    L += ["", "## DRC report cap (kicad-cli: 199 per type, 499 for clearance)", ""]
    for label, d in res.items():
        for who in ("champion", "reference"):
            c = d[who]["drc_cap"]
            L.append(f"- {label}, {who}: drc_capped on {c['drc_capped_boards']} boards {c['boards_per_capped_type']}; "
                     f"t3_lower_bound on {len(c['t3_lower_bound_boards'])} {c['t3_lower_bound_boards'] or ''}; "
                     f"unconnected, short or clearance types capped: {c['t1_t2_types_capped'] or 'none'}.")
    L += ["", "Every row of the four files carries drc_capped and t3_lower_bound. Where t3_lower_bound is true, T3 is a "
          "lower bound; T1 and T2 are exact unless a type is listed as capped above.", "",
          "## Runs", ""]
    for label, d in res.items():
        for r in d["champion"]["runs"] + [d["reference"]["run"]]:
            L.append(f"- {label} {r['id']}: wall {r['wall_s']} s, CPU {r['cpu_s']} s, load at end {r['load_end']}, "
                     f"CPUs {r['affinity']}, canary gate {r['canary_gate'].get('flagged')} of "
                     f"{r['canary_gate'].get('total')}.")
    L += ["", "## Checks that passed before publishing", "",
          "- eval/compare.py and eval/baselines/publish.py are unchanged since the release commit.",
          "- Every run: evaluator e5 at 55827e7, publish.status e5, canary gate complete, job record done with rc 0, "
          "router commit as expected, row count, compare.aggregate of the rows equal to the stored summary aggregate.",
          "- Champion rows equal scoreboard/noise/e5-<suite>.json board by board (T2 per run, mean, spread, clean).",
          "- Champion group means from the three runs' rows equal the mean of the noise file's run means to 5 "
          "decimals: " + ", ".join(f"{label} {g} {f5(c['mean_of_run_means_T2'])}" for label, d in res.items()
                                   for g, c in d["champion"]["groups"].items()) + ".",
          "- Reference rows rebuild the run summary byte for byte (summary_sha256).", "",
          "## Files", ""]
    for label in res:
        L.append(f"- {champ_file(label)}, {ref_file(label)}")
    L += ["- scoreboard/champions.json: evaluator e5; dev-v2 and dev-v1 point at these files; the e3 block is under "
          "previous; smoke-v1 has no e5 rows and keeps its e3 entry.",
          "- The v20 rows (runs/eval/fr-keepout@v20-e5) were not opened, published or compared (pcb-wfb).", ""]
    return "\n".join(L)


def champions(res: dict, old: dict) -> dict:
    m = res["dev-v2"]["champion"]["meta"]
    suites = dict(old.get("suites") or {})
    first = old.get("evaluator") != RELEASE
    for label, d in res.items():
        c, r = d["champion"], d["reference"]
        prev = suites.get(label) or {}
        suites[label] = {
            "suite": SUITES[label][0], "suite_sha256": c["suite_sha256"], "suite_role": c["meta"].get("suite_role"),
            "champion": CHAMPION, "champion_spec": "router/candidates/fr-keepout.json at 20c48ec (spec version 16)",
            "champion_router_commit": ROUTER_COMMIT, "champion_results": champ_file(label),
            "champion_results_sha256": d["champion_sha256"], "champion_runs": [x["summary"] for x in c["runs"]],
            "champion_runs_sha256": [x["summary_sha256"] for x in c["runs"]], "champion_evaluator": RELEASE,
            "champion_bar": "per board, T2 = the mean of its 3 A/A runs (program.md, New champion)",
            "champion_mean_T2": {g: x["mean_T2"] for g, x in c["groups"].items()},
            "noise": c["noise_file"],
            "decided_by": "no promote decision: fr-keepout@v16 stays the champion (e2 promote vs fr-keepout@v13, "
                          "pcb-xu1; one router is champion on every suite, lead rule pcb-urr) and is re-scored under "
                          "e5 because every champion and baseline is re-scored after an evaluator release "
                          "(eval/PROTOCOL.md). Rows: scoreboard/reports/2026-10-10-e5-champion-rows.md (pcb-2mc "
                          "step 4, lead PLAN c20261009-234745)",
            "reference_baseline": REF, "reference_spec": f"eval/baselines/freerouting.json at {RELEASE_COMMIT}",
            "reference_results": ref_file(label), "reference_run": r["run"]["summary"],
            "reference_evaluator": RELEASE, "reference_runs": 1,
            "since": prev.get("since") or TODAY, "e5_rows_since": prev.get("e5_rows_since") or TODAY,
            "note": "No champion_run: the bar is a 3-run mean, so there is no single pinned run for "
                    "report_candidate.py to pair a candidate with; how a candidate is compared with the bar is "
                    "fixed in pcb-wfb. The reference is one run (reference_run, rebuildable from reference_results). "
                    + ("dev-v2 promotes and decides line_gain" if label == "dev-v2" else "dev-v1 only guards")
                    + " (eval/PROTOCOL.md, suite roles under e5)."}
        # the same champion's rows under the previous evaluator (not a previous champion: that chain stays in
        # previous.suites.<label>.previous_champion)
        e3 = prev if first else ((old.get("previous") or {}).get("suites") or {}).get(label) or {}
        if e3:
            suites[label]["previous_rows"] = {k: e3.get(k) for k in (
                "champion", "champion_results", "champion_run", "champion_evaluator")}
    if not first:
        return old | {"suites": {k: suites[k] for k in ["smoke-v1", *res] if k in suites}}
    last = subprocess.run(["git", "log", "-1", "--format=%h", "--", "scoreboard/champions.json"], cwd=ROOT,
                          capture_output=True, text=True).stdout.strip()
    previous = {"evaluator": old.get("evaluator"), "release_commit": old.get("release_commit"),
                "champions_json_commit": last, "decided_by": old.get("decided_by"),
                "suites": {k: v for k, v in (old.get("suites") or {}).items() if k in res},
                "note": "e3 results are never compared with e5 results (compare._SAME includes evaluator). This file "
                        "went from the e3 block to the e5 block; it never held an e4 block.",
                "previous": old.get("previous")}
    return {"evaluator": RELEASE, "release_commit": m.get("eval_commit"), "eval_tree": EVAL_TREE,
            "decided_by": "eval/RELEASES e5 = 716d345 (release commit 55827e7); every champion and baseline is "
                          "re-scored under e5 (eval/PROTOCOL.md). Lead task pcb-2mc step 4 (PLAN c20261009-234745): "
                          "champion rows from three A/A runs of fr-keepout@v16, reference from one run of plain "
                          "Freerouting 2.4.1, on dev-v2 and dev-v1. No promote decision: the champion is unchanged.",
            "note": "smoke-v1 has no e5 rows: its entry still holds the e3 champion rows and the e2 reference "
                    "(champion_evaluator e3, reference_evaluator e2), which are not comparable with e5 results. "
                    "Noise floors: scoreboard/noise/e5-dev-v2.json and e5-dev-v1.json.",
            "previous": previous, "default": old.get("default"),
            "suites": {k: suites[k] for k in ["smoke-v1", *res] if k in suites}}


def main() -> int:
    check = "--check" in sys.argv[1:]
    records = [(f"runs/referee/e5-aa/{f}", r) for f in RECORDS
               for r in json.loads((HERE / f).read_text()).get("runs", [])]
    problems: list = []
    if subprocess.run(["git", "diff", "--quiet", RELEASE_COMMIT, "--", *RELEASE_FILES], cwd=ROOT).returncode != 0:
        problems.append(f"{RELEASE_FILES} differ from the release commit {RELEASE_COMMIT} (or git failed)")
    res = {}
    for label in SUITES:
        c, r = build_champion(label, records, problems), build_reference(label, records, problems)
        if sorted(b["board"] for b in c["boards"]) != sorted(b["board"] for b in r["boards"]) \
                or c["suite_sha256"] != r["meta"].get("suite_sha256"):
            problems.append(f"{label}: champion and reference boards or suite differ")
            continue
        text = json.dumps(c, indent=1) + "\n"
        res[label] = {"champion": c, "reference": r, "ahead": baseline_ahead(c, r), "champion_text": text,
                      "champion_sha256": sha_text(text)}
    short = {"problems": problems[:10], "n_problems": len(problems), "written": []}
    for label, d in res.items():
        short[label] = {"champion": {g: [x["mean_T2"], x["clean_by_run"], x["clean_in_all_runs"], x["T0_failures"],
                                         len(x["error_boards"])]
                                     for g, x in d["champion"]["groups"].items()},
                        "reference": {g: [x["mean_T2"], x["clean"], len(x["T0_failures"]), x["T1_shorts_total"],
                                          len(x["errors"])]
                                      for g, x in d["reference"]["groups"].items()},
                        "capped": [d["champion"]["drc_cap"]["drc_capped_boards"],
                                   len(d["champion"]["drc_cap"]["t3_lower_bound_boards"]),
                                   d["reference"]["drc_cap"]["drc_capped_boards"],
                                   len(d["reference"]["drc_cap"]["t3_lower_bound_boards"])],
                        "reference_ahead": len(d["ahead"]["ahead"])}
    if not problems and not check:
        for label, d in res.items():
            (ROOT / champ_file(label)).write_text(d["champion_text"])
            (ROOT / ref_file(label)).write_text(json.dumps(d["reference"], indent=1) + "\n")
            short["written"] += [champ_file(label), ref_file(label)]
        cj = ROOT / "scoreboard/champions.json"
        cj.write_text(json.dumps(champions(res, json.loads(cj.read_text())), indent=1) + "\n")
        (ROOT / REPORT).write_text(report(res))
        (ROOT / DETAILS).write_text(json.dumps({label: {"ahead": d["ahead"], "champion_groups": d["champion"]["groups"],
                                                        "reference_groups": d["reference"]["groups"]}
                                                for label, d in res.items()}, indent=1) + "\n")
        short["written"] += ["scoreboard/champions.json", REPORT, DETAILS]
    print(json.dumps(short))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
