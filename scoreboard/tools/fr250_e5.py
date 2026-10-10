"""Plain Freerouting 2.5.0 against plain Freerouting 2.4.1 on dev-v2 under e5, from stored runs only (pcb-14j step 2).

Nothing is routed or re-scored. Reads runs/eval/freerouting-2.5.0-e5-r{1,2}/dev-v2 (job record
runs/referee/e5-aa/job3-record.json), the published 2.4.1 reference rows (ONE run, freerouting-2.4.1-e5-aa1), the
champion bar (for each board's v16 spread) and the dev-v2 noise floor. Publishes each 2.5.0 run as reference baseline
rows the way scoreboard/tools/rows_e5.py publishes 2.4.1 (same extra keys, DRC-cap flags) and writes the verdict.

Definitions, fixed before any 2.5.0 row was read (program.md, Plateau and pivot rules, Gain):
- T2 of a row = its T2, 0 for an error row (as eval/compare.aggregate and the champion bar count it). 2.5.0's T2 on
  a board = the mean of its 2 runs. T0 and clean of a row = eval/compare.board_value of that row.
- threshold(board) = max(0.03, 3 x the board's v16 spread in the e5 bar file). win: diff > threshold; loss: diff <
  -threshold, diff = 2.5.0 T2 - 2.4.1 T2.
- rule 1: mean diff >= max(noise floor, min(0.01, (1 - 2.4.1 mean) / 4)).
- rule 2: 2 or more boards not clean on 2.4.1 and clean in BOTH 2.5.0 runs (the second run is the confirmation),
  and no board clean on 2.4.1 that is not clean in both 2.5.0 runs.
- rule 3: a board up by 0.10 or more in BOTH runs, and no loss.
- never a gain: a board that passes T0 on 2.4.1 and fails T0 in either 2.5.0 run (new T0 failure); a board with 0
  shorts on 2.4.1 and a short in either 2.5.0 run (new T1 failure).
- dev-v2 has no synthetic boards and 2.5.0 has no e5 run on dev-v1: the synthetic guard is NOT measured here.
READING (bottom of this file) is the only text written after the numbers were seen.

Checks (any failure: nothing is written, exit 1): eval/compare.py and eval/baselines/publish.py equal to the release
commit; job record done, rc 0, 56 rows, 0 censored; every check of rows_e5.read_run; publish status e5 and rebuild
sha; same boards, inputs, suite, budget, hardware and KiCad as the 2.4.1 rows; Freerouting printed v2.5.0 in every
board log that has a version line; recomputed means equal to the stored aggregates.

Usage: uv run python scoreboard/tools/fr250_e5.py [--check]     (--check writes nothing)
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import rows_e5 as R  # noqa: E402

cmp, pub, rc = R.cmp, R.pub, R.rc
NEW, OLD = "freerouting-2.5.0", "freerouting-2.4.1"
RUNS = ["freerouting-2.5.0-e5-r1", "freerouting-2.5.0-e5-r2"]
OLD_RUN = "freerouting-2.4.1-e5-aa1"
LABEL, FOLDER, N = "dev-v2", "dev-v2", 56
RECORD = "runs/referee/e5-aa/job3-record.json"
OLD_FILE = "scoreboard/baselines/freerouting-2.4.1-e5-dev-v2.json"
BAR_FILE = "scoreboard/baselines/fr-keepout-v16-e5-dev-v2.json"
NOISE_FILE = "scoreboard/noise/e5-dev-v2.json"
REPORT = "scoreboard/reports/2026-10-10-freerouting-2.5.0-e5"
HORT = "pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4"
TODAY = "2026-10-10"
EPS = 1e-9


def run_file(k: int) -> str:
    return f"scoreboard/baselines/{NEW}-e5-r{k}-{LABEL}.json"


def fr_log(run_id: str, board: str, seed) -> dict:
    """What the baseline wrapper logged and the version Freerouting itself printed for one board."""
    d = ROOT / "runs/eval" / run_id / FOLDER / board / f"s{seed}"
    out: dict = {"exit": None, "fr_s": None, "job_timeout_s": None, "printed": None, "unrouted": None}
    try:
        for line in (d / "candidate.log").read_text(errors="replace").splitlines():
            if line.startswith("{"):
                try:
                    j = json.loads(line)
                except ValueError:
                    continue
                if isinstance(j, dict) and "freerouting_exit" in j:
                    out.update(exit=j.get("freerouting_exit"), fr_s=j.get("freerouting_s"),
                               job_timeout_s=j.get("job_timeout_s"), unrouted=(j.get("fr_final") or {}).get("unrouted"))
        with (d / "fr-work/freerouting.log").open(errors="replace") as f:
            m = re.search(r"Freerouting v(\d+\.\d+\.\d+)", "".join(f.readline() for _ in range(6)))
        out["printed"] = m.group(1) if m else None
    except OSError:
        pass
    return out


def find_floor(noise: dict) -> list:
    found: list = []

    def walk(x, path):
        if isinstance(x, dict):
            if isinstance(x.get("noise_floor"), (int, float)):
                found.append(("/".join(path), x["noise_floor"]))
            for k, v in x.items():
                walk(v, path + [str(k)])
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, path + [str(i)])
    walk(noise, [])
    return found


def build_run(k: int, run_id: str, records: list, problems: list) -> dict:
    run = R.read_run(run_id, FOLDER, N, records, problems, R.RELEASE_COMMIT)
    with tempfile.TemporaryDirectory() as td:
        d = json.loads(pub.publish(ROOT / run["summary"], out_dir=Path(td)).read_text())
    if d["status"] != R.RELEASE:
        problems.append(f"{run_id}: publish status {d['status']}")
    if R.sha_text(rc.rebuild_summary_text(d)) != d["summary_sha256"] or d["summary_sha256"] != run["summary_sha256"]:
        problems.append(f"{run_id}: the published rows do not rebuild the run summary")
    budget = (d["meta"].get("budget") or {}).get("wall_s_per_board")
    for b in d["boards"]:
        x = run["rows"][b["board"]]
        capped, capped_err = R.cap_flags(b.get("detail"))
        err = (b.get("detail") or {}).get("error") or ("error row" if R.is_error(b["status"], b["tiers"]) else None)
        b.update({"group": R.group_of(b["board"]), "censored": x["censored"], "cpu_s": x["cpu_s"],
                  "T0_ok": bool(R.ev(b["tiers"])["T0"]), "error": err, "drc_capped": bool(capped),
                  "t3_lower_bound": bool(capped_err), "capped_types": capped,
                  "freerouting": fr_log(run_id, b["board"], b["seed"])})
        if x["censored"]:
            problems.append(f"{run_id}: censored row {b['board']}")
        if b["freerouting"]["printed"] not in (None, "2.5.0"):
            problems.append(f"{run_id}: {b['board']} Freerouting printed {b['freerouting']['printed']}")
    d.update({"published_as": run_file(k), "reference_baseline": NEW, "release": R.RELEASE,
              "release_commit": d["meta"].get("eval_commit"), "eval_tree": R.EVAL_TREE, "suite": LABEL,
              "suite_folder": FOLDER, "n_runs": 1, "run_of": f"{k} of {len(RUNS)}", "task": "pcb-14j step 2",
              "generated_by": "scoreboard/tools/fr250_e5.py",
              "runs_note": f"Run {k} of 2 of plain Freerouting 2.5.0 ({run_id}); not the inner router of any "
                           "version and not the reference of champions.json (that stays 2.4.1). Rows as "
                           "eval/baselines/publish.py writes them plus the extra keys of the 2.4.1 reference file "
                           "and freerouting (wrapper exit, seconds, unrouted, version Freerouting printed).",
              "run": R.run_record(k, run), "groups": {"real": R.reference_group(d["boards"], budget)},
              "drc_cap": R.cap_summary(d["boards"])})
    return d


def build_table(old: dict, runs: list, bar: dict) -> list:
    ob = {b["board"]: b for b in old["boards"]}
    nb = [{b["board"]: b for b in d["boards"]} for d in runs]
    cb = {b["board"]: b for b in bar["boards"]}
    table = []
    for board in sorted(ob):
        o, ns = ob[board], [x[board] for x in nb]
        eo, es = R.ev(o["tiers"]), [R.ev(n["tiers"]) for n in ns]
        t_old, ts = R.t2_of(o["tiers"]), [R.t2_of(n["tiers"]) for n in ns]
        spread = cb[board]["T2_spread"] or 0.0
        new = sum(ts) / len(ts)
        table.append({"board": board, "old_T2": R.r6(t_old), "new_T2": R.r6(new), "new_T2_by_run": [R.r6(t) for t in ts],
                      "diff": R.r6(new - t_old), "v16_spread": spread, "threshold": R.r6(max(0.03, 3 * spread)),
                      "old_clean": bool(eo["clean"]), "new_clean_runs": sum(bool(e["clean"]) for e in es),
                      "new_runs": len(ns), "old_T0_ok": bool(eo["T0"]), "new_T0_ok_by_run": [bool(e["T0"]) for e in es],
                      "old_T1": eo["T1"], "new_T1_by_run": [e["T1"] for e in es],
                      "old_T3": eo["T3"], "new_T3_by_run": [e["T3"] for e in es],
                      "old_error": o.get("error"), "new_error_by_run": [n["error"] for n in ns],
                      "old_runtime_s": o["runtime_s"], "new_runtime_s_by_run": [n["runtime_s"] for n in ns],
                      "r1_minus_r2": R.r6(ts[0] - ts[-1]),
                      "new_unrouted_by_run": [n["freerouting"]["unrouted"] for n in ns]})
    return table


def judge(table: list, floor: float) -> dict:
    """The Gain rules on the per-board table (pure; definitions in the module docstring)."""
    n = len(table)
    old_mean = sum(r["old_T2"] for r in table) / n
    new_mean = sum(r["new_T2"] for r in table) / n
    need = max(floor, min(0.01, (1.0 - old_mean) / 4))
    names = lambda rows: sorted(r["board"] for r in rows)  # noqa: E731
    wins = [r for r in table if r["diff"] > r["threshold"] + EPS]
    losses = [r for r in table if -r["diff"] > r["threshold"] + EPS]
    newly = [r for r in table if not r["old_clean"] and r["new_clean_runs"] == r["new_runs"]]
    once = [r for r in table if not r["old_clean"] and 0 < r["new_clean_runs"] < r["new_runs"]]
    unclean = [r for r in table if r["old_clean"] and r["new_clean_runs"] < r["new_runs"]]
    up10 = [r for r in table if min(r["new_T2_by_run"]) - r["old_T2"] >= 0.10 - EPS]
    new_t0 = [r for r in table if r["old_T0_ok"] and not all(r["new_T0_ok_by_run"])]
    fixed_t0 = [r for r in table if not r["old_T0_ok"] and all(r["new_T0_ok_by_run"])]
    new_t1 = [r for r in table if r["old_T1"] == 0 and max((x or 0) for x in r["new_T1_by_run"]) > 0]
    r1 = new_mean - old_mean >= need - EPS
    r2 = len(newly) >= 2 and not unclean
    r3 = bool(up10) and not losses
    met = [name for name, ok in (("rule 1: mean T2", r1), ("rule 2: clean boards", r2), ("rule 3: one board +0.10", r3))
           if ok]
    veto = bool(new_t0 or new_t1)
    return {"gain": bool(met) and not veto,
            "rule": ("a new T0 or T1 failure is never a gain" if veto else met[0] if met else "no Gain rule met"),
            "rules_met": met, "veto": veto, "old_mean_T2": R.r6(old_mean), "new_mean_T2": R.r6(new_mean),
            "mean_diff": R.r6(new_mean - old_mean), "needed": R.r6(need), "noise_floor": floor,
            "rule1": r1, "rule2": r2, "rule3": r3, "wins": names(wins), "losses": names(losses),
            "newly_clean_both_runs": names(newly), "clean_in_one_run_only": names(once),
            "became_unclean": names(unclean), "up_0.10_both_runs": names(up10),
            "new_T0_failures": names(new_t0), "fixed_T0_failures": names(fixed_t0), "new_T1_failures": names(new_t1)}


def time_block(boards: list, run_id: str, budget, with_log=None) -> dict:
    logs = [with_log(b) if with_log else fr_log(run_id, b["board"], b["seed"]) for b in boards]
    exits: dict = {}
    for x in logs:
        exits[str(x["exit"])] = exits.get(str(x["exit"]), 0) + 1
    return {"run": run_id, "sum_runtime_s": round(sum(b["runtime_s"] or 0 for b in boards), 1),
            "sum_cpu_s": round(sum(b.get("cpu_s") or 0 for b in boards), 1),
            "at_or_over_budget": sorted(b["board"] for b in boards if budget and (b["runtime_s"] or 0) >= budget),
            "freerouting_exit_counts": dict(sorted(exits.items())),
            "rows_at_freerouting_job_timeout": sum(1 for x in logs if x["fr_s"] is not None and x.get("job_timeout_s")
                                                   and x["fr_s"] >= x["job_timeout_s"]),
            "max_runtime_s": max((b["runtime_s"] or 0) for b in boards)}


def short(b: str) -> str:
    return b.removeprefix("pcbench__")


def report_md(rep: dict) -> str:
    j, a, t = rep["rules"], rep["aggregates"], rep["time"]
    rows = {r["board"]: r for r in rep["boards"]}
    L = [f"# Plain Freerouting 2.5.0 against plain 2.4.1 on dev-v2, evaluator e5 ({TODAY}, pcb-14j step 2)", "",
         f"Referee, release e5 at {rep['release_commit'][:7]}. Stored runs only, nothing routed in this step. 2.5.0: 2 "
         f"runs ({', '.join(RUNS)}; job record {RECORD}), 56 rows each, 0 censored. 2.4.1: ONE run ({OLD_RUN}), so it "
         "has no spread of its own; thresholds use each board's v16 spread from the e5 bar. Generator: "
         "scoreboard/tools/fr250_e5.py (the definitions were fixed in its docstring before any 2.5.0 row was read). "
         f"Data: {REPORT}.json. Baseline rows: {run_file(1)}, {run_file(2)}.", "",
         "## Verdict", "",
         f"**{'YES' if j['gain'] else 'NO'}: by the program.md Gain rules on the 56 real boards, plain Freerouting 2.5.0 "
         f"is {'better' if j['gain'] else 'not better'} than plain 2.4.1 under KiCad DRC (deciding rule: {j['rule']}).** "
         f"Mean T2 {j['new_mean_T2']:.5f} (per board the mean of 2 runs; run 1 {a['new_run_mean_T2'][0]:.5f}, run 2 "
         f"{a['new_run_mean_T2'][1]:.5f}) against {j['old_mean_T2']:.5f} (one run): {j['mean_diff']:+.5f}, needed "
         f"{j['needed']:.5f} (floor {j['noise_floor']}); paired bootstrap 95% interval of the per-board difference "
         f"[{a['bootstrap']['lo']:+.5f}, {a['bootstrap']['hi']:+.5f}]. Past max(.03, 3 x v16 spread): "
         f"{len(j['wins'])} boards up, {len(j['losses'])} down. Clean boards: {a['new_clean_by_run'][0]} and "
         f"{a['new_clean_by_run'][1]} of 56 against {a['old_clean']}; {len(j['newly_clean_both_runs'])} newly clean in "
         f"both runs, {len(j['became_unclean'])} no longer clean. T0 failures: {a['new_T0_failures_by_run']} against "
         f"{a['old_T0_failures']} (new: {len(j['new_T0_failures'])}, fixed: {len(j['fixed_T0_failures'])}). Shorts "
         f"(total T1): {a['new_T1_total_by_run']} against {a['old_T1_total']}; boards with new shorts: "
         f"{len(j['new_T1_failures'])}. Rows at or over the 300 s budget: "
         f"{[len(x['at_or_over_budget']) for x in t['new']]} against {len(t['old']['at_or_over_budget'])}. "
         f"Without the {len(a['error_boards'])} board(s) that have an error row in either version (arithmetic only): "
         f"{a['arith_new_mean_T2']:.5f} against {a['arith_old_mean_T2']:.5f} ({a['arith_diff']:+.5f}). The synthetic "
         "guard is not measured: dev-v2 has no synthetic boards and 2.5.0 has no e5 run on dev-v1. Freerouting 2.5.0 "
         "was developed on the PCBench boards, the hidden test included, and all 56 dev-v2 boards are PCBench boards: "
         "a yes here proves less than it would for a router that never saw them.", "",
         rep["reading"], "",
         "## Gain rules", "", "rule | met | numbers", "--- | --- | ---",
         f"1 mean T2 | {'yes' if j['rule1'] else 'no'} | {j['mean_diff']:+.5f} against {j['needed']:.5f}",
         f"2 clean boards | {'yes' if j['rule2'] else 'no'} | newly clean in both runs {len(j['newly_clean_both_runs'])}, "
         f"clean in one run only {len(j['clean_in_one_run_only'])}, no longer clean {len(j['became_unclean'])}",
         f"3 one board +0.10 | {'yes' if j['rule3'] else 'no'} | boards up 0.10 in both runs "
         f"{len(j['up_0.10_both_runs'])}, losses {len(j['losses'])}",
         f"never a gain | {'applies' if j['veto'] else 'does not apply'} | new T0 failures "
         f"{[short(b) for b in j['new_T0_failures']]}, new T1 failures {[short(b) for b in j['new_T1_failures']]}", "",
         "## Boards past the threshold", "",
         "board | 2.4.1 T2 | 2.5.0 r1 | r2 | diff | threshold | 2.4.1 clean | 2.5.0 clean runs | T1 2.4.1 / r1 / r2",
         "--- | --- | --- | --- | --- | --- | --- | --- | ---"]
    for kind in ("wins", "losses"):
        for b in sorted(j[kind], key=lambda b: -abs(rows[b]["diff"])):
            r = rows[b]
            L.append(f"{short(b)} | {r['old_T2']:.3f} | {r['new_T2_by_run'][0]:.3f} | {r['new_T2_by_run'][1]:.3f} | "
                     f"{r['diff']:+.3f} | {r['threshold']:.3f} | {'yes' if r['old_clean'] else 'no'} | "
                     f"{r['new_clean_runs']} | {r['old_T1']} / {r['new_T1_by_run'][0]} / {r['new_T1_by_run'][1]}")
    v = rep["r1_vs_r2"]
    L += ["", "## Clean, T0, T1", "",
          f"- Newly clean in both runs: {[short(b) for b in j['newly_clean_both_runs']] or 'none'}.",
          f"- Clean in one 2.5.0 run only (2.4.1 not clean): {[short(b) for b in j['clean_in_one_run_only']] or 'none'}.",
          f"- Clean on 2.4.1, not clean in both 2.5.0 runs: {[short(b) for b in j['became_unclean']] or 'none'}.",
          f"- Boards with shorts: 2.4.1 {[short(b) for b in a['old_boards_with_shorts']] or 'none'}; 2.5.0 run 1 "
          f"{[short(b) for b in a['new_boards_with_shorts_by_run'][0]] or 'none'}, run 2 "
          f"{[short(b) for b in a['new_boards_with_shorts_by_run'][1]] or 'none'}.",
          f"- DRC reports at kicad-cli's cap (boards): 2.4.1 {a['old_drc_capped']}, 2.5.0 {a['new_drc_capped_by_run']}; "
          f"T3 a lower bound on {a['old_t3_lower_bound']} and {a['new_t3_lower_bound_by_run']} boards; capped T1/T2 "
          f"types: {a['new_t12_capped_by_run']}.", "",
          "## Caveat (a): run 1 against run 2", "",
          "Run 1 (23:33 to 00:11) overlapped the builder's foreground routing of 12 placement boards on CPUs "
          "8-15,24-31 (pcb-byh step 2, inside 23:53 to 00:02); run 2 (00:11 to 00:48) had only a placer-only "
          f"measurement beside it (pcb-yf8, 00:28 to 00:30). Run means {a['new_run_mean_T2'][0]:.5f} and "
          f"{a['new_run_mean_T2'][1]:.5f}. Boards with different T2 in the two runs: {v['boards_differing']} of 56"
          + (" (" + ", ".join(f"{short(x['board'])} {x['r1']:.3f} / {x['r2']:.3f}, threshold {x['threshold']:.3f}"
                              for x in v["differing"][:5]) + ")" if v["differing"] else "") + "; "
          f"by more than max(.03, 3 x v16 spread): {len(v['over_threshold'])}"
          + (": " + ", ".join(f"{short(x['board'])} ({x['r1']:.3f} / {x['r2']:.3f})" for x in v["over_threshold"])
             if v["over_threshold"] else "") + f". Clean status differs on {len(v['clean_flips'])} boards"
          + (": " + ", ".join(short(b) for b in v["clean_flips"]) if v["clean_flips"] else "") + ".", "",
          "## Caveat (b): error rows", ""]
    for k, errs in enumerate(rep["errors"]["new_by_run"], 1):
        L.append(f"- 2.5.0 run {k}: " + ("; ".join(f"{short(b)}: {e}" for b, e in errs.items()) or "no error row") + ".")
    L.append("- 2.4.1: " + ("; ".join(f"{short(b)}: {e}" for b, e in rep["errors"]["old"].items()) or "no error row")
             + " (pcb-bmg).")
    h = rep["horticulture"]
    L += [f"- {short(HORT)} on 2.5.0: T2 {h['new_T2_by_run']}, T0 ok {h['new_T0_ok_by_run']}, shorts "
          f"{h['new_T1_by_run']}, clean runs {h['new_clean_runs']}, error {h['new_error_by_run']}, Freerouting unrouted "
          f"{h['new_unrouted_by_run']}; 2.4.1 scored it T2 {h['old_T2']} with error {h['old_error']!r}.",
          "- An error row counts as e5 counts it (T0 failure, T2 = 0). Mean with error rows: "
          f"{j['new_mean_T2']:.5f} against {j['old_mean_T2']:.5f}; without boards {[short(b) for b in a['error_boards']]} "
          f"(arithmetic only): {a['arith_new_mean_T2']:.5f} against {a['arith_old_mean_T2']:.5f}.", "",
          "## Time and CPU", "",
          "run | sum of board runtimes s | sum of board CPU s | CPU / runtime | rows at or over 300 s | "
          "rows at Freerouting's job timeout | Freerouting exit counts | max runtime s",
          "--- | --- | --- | --- | --- | --- | --- | ---"]
    for x in [t["old"], *t["new"]]:
        L.append(f"{x['run']} | {x['sum_runtime_s']} | {x['sum_cpu_s']} | "
                 f"{x['sum_cpu_s'] / x['sum_runtime_s']:.2f} | {len(x['at_or_over_budget'])} | "
                 f"{x['rows_at_freerouting_job_timeout']} | {x['freerouting_exit_counts']} | {x['max_runtime_s']}")
    L += ["", "Both specs ask Freerouting for 1 thread and give each board the same 300 s wall budget; the budget "
          "is wall time, so a router that uses more CPU inside it gets more compute.", "",
          "No line_gain (plain Freerouting belongs to no method line), no hidden-test run, no champions.json change, "
          "nothing appended to scoreboard/evaluated.txt.", ""]
    return "\n".join(L)


def main() -> int:
    check = "--check" in sys.argv[1:]
    problems: list = []
    if subprocess.run(["git", "diff", "--quiet", R.RELEASE_COMMIT, "--", *R.RELEASE_FILES], cwd=ROOT).returncode != 0:
        problems.append(f"{R.RELEASE_FILES} differ from the release commit {R.RELEASE_COMMIT} (or git failed)")
    rec = json.loads((ROOT / RECORD).read_text())
    for r in rec["runs"]:
        if r.get("status") != "done" or r.get("rc") != 0 or r.get("rows") != N or r.get("censored"):
            problems.append(f"record {r.get('id')}: status {r.get('status')} rc {r.get('rc')} rows {r.get('rows')} "
                            f"censored {r.get('censored')}")
    runs = [build_run(k, rid, [(RECORD, r) for r in rec["runs"]], problems) for k, rid in enumerate(RUNS, 1)]
    old, bar = json.loads((ROOT / OLD_FILE).read_text()), json.loads((ROOT / BAR_FILE).read_text())
    floors = [f for f in find_floor(json.loads((ROOT / NOISE_FILE).read_text())) if "real" in f[0]]
    if len(floors) != 1:
        problems.append(f"noise floor of the real boards not unique in {NOISE_FILE}: {floors}")
    for d in runs:
        if any(d["meta"].get(k) != old["meta"].get(k) for k in R.SAME):
            problems.append(f"{d['run']['id']}: meta differs from the 2.4.1 rows on {R.SAME}")
        if {b["board"]: b["input_sha256"] for b in d["boards"]} != {b["board"]: b["input_sha256"] for b in old["boards"]}:
            problems.append(f"{d['run']['id']}: boards or inputs differ from the 2.4.1 rows")
    table = build_table(old, runs, bar)
    j = judge(table, floors[0][1] if floors else 0.005)
    budget = (old["meta"].get("budget") or {}).get("wall_s_per_board")
    run_means = [sum(r["new_T2_by_run"][k] for r in table) / N for k in range(len(runs))]
    for k, d in enumerate(runs):
        if abs(run_means[k] - d["aggregate"]["mean_T2"]) > 1e-6:
            problems.append(f"{d['run']['id']}: recomputed mean T2 differs from the stored aggregate")
    if abs(j["old_mean_T2"] - old["groups"]["real"]["mean_T2"]) > 1e-6:
        problems.append("2.4.1: recomputed mean T2 differs from the published group mean")
    err_boards = sorted(r["board"] for r in table if r["old_error"] or any(r["new_error_by_run"]))
    keep = [r for r in table if r["board"] not in err_boards]
    g = [d["groups"]["real"] for d in runs]
    agg = {"new_run_mean_T2": [R.r6(m) for m in run_means], "bootstrap": cmp.bootstrap([r["diff"] for r in table]),
           "old_clean": old["groups"]["real"]["clean"], "new_clean_by_run": [x["clean"] for x in g],
           "old_T0_failures": len(old["groups"]["real"]["T0_failures"]),
           "new_T0_failures_by_run": [len(x["T0_failures"]) for x in g],
           "new_T0_failure_boards_by_run": [x["T0_failures"] for x in g],
           "old_T1_total": old["groups"]["real"]["T1_shorts_total"],
           "new_T1_total_by_run": [x["T1_shorts_total"] for x in g],
           "old_boards_with_shorts": old["groups"]["real"]["boards_with_shorts"],
           "new_boards_with_shorts_by_run": [x["boards_with_shorts"] for x in g],
           "old_mean_T3": old["groups"]["real"]["mean_T3"], "new_mean_T3_by_run": [x["mean_T3"] for x in g],
           "old_drc_capped": old["drc_cap"]["drc_capped_boards"],
           "new_drc_capped_by_run": [d["drc_cap"]["drc_capped_boards"] for d in runs],
           "old_t3_lower_bound": len(old["drc_cap"]["t3_lower_bound_boards"]),
           "new_t3_lower_bound_by_run": [len(d["drc_cap"]["t3_lower_bound_boards"]) for d in runs],
           "new_t12_capped_by_run": [d["drc_cap"]["t1_t2_types_capped"] for d in runs],
           "error_boards": err_boards,
           "arith_old_mean_T2": R.r6(sum(r["old_T2"] for r in keep) / len(keep)),
           "arith_new_mean_T2": R.r6(sum(r["new_T2"] for r in keep) / len(keep))}
    agg["arith_diff"] = R.r6(agg["arith_new_mean_T2"] - agg["arith_old_mean_T2"])
    agg["arith_bootstrap"] = cmp.bootstrap([r["diff"] for r in keep])
    agg["v16_bar_mean_T2"] = R.r6(sum(b["T2"] or 0.0 for b in bar["boards"]) / len(bar["boards"]))
    agg["v16_bar_T1_worst_of_3_total"] = sum(b["T1_shorts"] or 0 for b in bar["boards"])
    reading = READING.format(lo=agg["arith_bootstrap"]["lo"], hi=agg["arith_bootstrap"]["hi"], arith=agg["arith_diff"],
                             v16_mean=agg["v16_bar_mean_T2"], v16_t1=agg["v16_bar_T1_worst_of_3_total"])
    over = [{"board": r["board"], "r1": r["new_T2_by_run"][0], "r2": r["new_T2_by_run"][1], "threshold": r["threshold"]}
            for r in table if abs(r["r1_minus_r2"]) > r["threshold"] + EPS]
    printed = [sum(1 for b in d["boards"] if b["freerouting"]["printed"] == "2.5.0") for d in runs]
    rep = {"id": f"{NEW}-e5-{LABEL}", "date": TODAY, "task": "pcb-14j step 2",
           "kind": "reference baseline check: no candidate, no line_gain, no promotion, no hidden-test run",
           "release": R.RELEASE, "release_commit": runs[0]["release_commit"], "suite": LABEL,
           "new": {"baseline": NEW, "runs": [d["run"] for d in runs], "published_as": [run_file(1), run_file(2)],
                   "boards_where_freerouting_printed_v2.5.0": printed},
           "old": {"baseline": OLD, "run": OLD_RUN, "n_runs": 1, "published_as": OLD_FILE},
           "verdict": {"better_on_real_boards": "yes" if j["gain"] else "no", "rule": j["rule"],
                       "synthetic_guard": "not measured (no synthetic boards in dev-v2, no 2.5.0 run on dev-v1)"},
           "rules": j, "aggregates": agg,
           "r1_vs_r2": {"boards_differing": sum(1 for r in table if abs(r["r1_minus_r2"]) > EPS), "over_threshold": over,
                        "differing": [{"board": r["board"], "r1": r["new_T2_by_run"][0], "r2": r["new_T2_by_run"][1],
                                       "threshold": r["threshold"]} for r in table if abs(r["r1_minus_r2"]) > EPS],
                        "clean_flips": sorted(r["board"] for r in table if 0 < r["new_clean_runs"] < r["new_runs"])},
           "errors": {"old": old["groups"]["real"]["errors"], "new_by_run": [x["errors"] for x in g]},
           "horticulture": next(r for r in table if r["board"] == HORT),
           "time": {"budget_s": budget,
                    "old": time_block(old["boards"], OLD_RUN, budget),
                    "new": [time_block(d["boards"], d["run"]["id"], budget, lambda b: b["freerouting"]) for d in runs],
                    "job_wall_s": [d["run"]["wall_s"] for d in runs], "old_job_wall_s": old["run"]["wall_s"]},
           "reading": reading, "boards": table}
    out = {"problems": problems[:10], "n_problems": len(problems), "written": [], "gain": j["gain"], "rule": j["rule"],
           "mean": [j["old_mean_T2"], j["new_mean_T2"], j["mean_diff"], j["needed"]], "runs": agg["new_run_mean_T2"],
           "wins_losses": [len(j["wins"]), len(j["losses"])], "clean": [agg["old_clean"], agg["new_clean_by_run"]],
           "T0": [agg["old_T0_failures"], agg["new_T0_failures_by_run"]],
           "T1": [agg["old_T1_total"], agg["new_T1_total_by_run"]], "new_T0_T1": [j["new_T0_failures"], j["new_T1_failures"]],
           "r1_vs_r2_over": len(over), "errors": rep["errors"], "printed_2.5.0": printed}
    if not problems and not check:
        for k, d in enumerate(runs, 1):
            (ROOT / run_file(k)).write_text(json.dumps(d, indent=1) + "\n")
        (ROOT / f"{REPORT}.json").write_text(json.dumps(rep, indent=1) + "\n")
        (ROOT / f"{REPORT}.md").write_text(report_md(rep))
        out["written"] = [run_file(1), run_file(2), f"{REPORT}.json", f"{REPORT}.md"]
    print(json.dumps(out))
    return 1 if problems else 0


# Written after the numbers were seen; everything above was fixed before.
READING = (
    "Referee reading (written after the numbers; the decision is the lead's). The Freerouting 2.5.0 check says no "
    "switch: on dev-v2 plain 2.5.0 does not meet program.md's condition \"better under KiCad DRC\". It completes "
    "less legal copper on 24 boards and more on 10. Its mean deficit is understated by the Horticulture board, where "
    "2.4.1's 0 is an evaluator error row (pcb-bmg) and not a routing result: without that board the difference is "
    "{arith:+.5f} with a paired 95% interval of [{lo:+.5f}, {hi:+.5f}] (arithmetic only), while with it the interval "
    "includes 0. 6 boards that 2.4.1 routes clean are not clean on 2.5.0 and 1 becomes clean; mean KiCad DRC errors "
    "per board (T3, a lower bound on capped boards) are 124.9 and 124.6 against 64.1. What 2.5.0 does better: no "
    "shorts (2.4.1 has 15, on Aleste-520EX and tiny-8088; on tiny-8088 2.5.0's T2 is 0.158 lower), no error row, 4 "
    "boards up by 0.10 or more in both runs (one of them the Horticulture board), and about 30 percent less wall time (board runtimes sum to 1717 s and "
    "1707 s against 2430 s) at 2.2 times the CPU (7810 s against 3502 s: 4.5 CPU seconds per wall second against "
    "1.4, although both specs ask for 1 thread; the cause was not looked into). Rule 2 fails twice (1 newly clean board "
    "where 2 are needed, 6 boards that lose clean status), rule 3 on the 24 losses. The two 2.5.0 runs agree almost exactly, so the load overlap of "
    "caveat (a) does not touch the result. Inner router: these numbers are about plain Freerouting and give no "
    "reason to move fr-keepout to 2.5.0; a keepout version on 2.5.0 was not measured. For scale, the champion bar "
    "(fr-keepout v16, inner router 2.4.1) has mean T2 {v16_mean:.5f} and {v16_t1} shorts (worst of its 3 runs, "
    "summed over the boards) on the same 56 boards. Trying 2.5.0 inside the line would be a new fr-keepout version.")

if __name__ == "__main__":
    sys.exit(main())
