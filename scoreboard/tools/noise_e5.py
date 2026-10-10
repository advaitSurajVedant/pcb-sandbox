#!/usr/bin/env python3
"""e5 noise floors from the champion's three A/A runs (pcb-2mc step 3; program.md "Plateau and pivot rules").

usage: uv run python scoreboard/tools/noise_e5.py [--check]

Reads runs/eval/fr-keepout@v16-e5-aa{1,2,3}/{dev-v2,dev}/ (results.jsonl, summary.json, per-board cpu.json) and the
job records runs/referee/e5-aa/job{1,2}-record.json. Writes scoreboard/noise/e5-dev-v2.json,
scoreboard/noise/e5-dev-v1.json and scoreboard/reports/2026-10-09-e5-noise-floor.md (--check: writes nothing).
Reads only stored rows: nothing is routed or re-scored here. Output has no timestamps, so a rerun is identical.

Per board: T2 of each run, spread = sample standard deviation (ddof 1) over the uncensored runs, clean per run,
noisy = spread above 0 or a clean flip. Censored = row status "timeout" (run_suite killed the board at the wall
cap) or a cpu.json left at status "started": kept in the file, listed apart, never scored. Any other error row
scores T2 0 and not clean (as eval/compare.py aggregates it).
Per group (real = boards not named synth-*, synthetic = synth-*):
  se_diff = sqrt(2 * sum_b s_b^2) / n     SE of a difference of two single-run mean T2s of one version over the
                                          group's n boards (boards independent; a board with fewer than 2
                                          uncensored runs gets the mean variance of the others)
  se_diff_run_means = sqrt(2) * sd(the run means)   cross-check with 2 degrees of freedom; it also sees a run-wide
                                          shift (machine load) that the per-board formula cannot
  noise_floor = max(2.5 * se_diff, 0.005)
Prints one JSON line. Exit 1 and no files if a consistency check fails.
"""
from __future__ import annotations

import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "runs/referee/e5-aa"  # job records (run artifacts, next to the job plans)
RELEASE = "e5"
RELEASE_COMMIT = "55827e7"
EVAL_TREE = "716d345"
CHAMPION = "fr-keepout@v16"
ROUTER_COMMIT = "20c48ec"
RUN_IDS = ["fr-keepout@v16-e5-aa1", "fr-keepout@v16-e5-aa2", "fr-keepout@v16-e5-aa3"]
SUITES = {"dev-v2": ("dev-v2", 56), "dev-v1": ("dev", 97)}  # label -> (run_suite folder, expected rows)
RECORDS = ["job1-record.json", "job2-record.json"]
REPORT = "scoreboard/reports/2026-10-09-e5-noise-floor.md"
SE_FORMULA = ("se_diff = sqrt(2 * sum_b s_b^2) / n: SE of a difference of two single-run mean T2s of one version "
              "over the group's n boards; s_b = sample standard deviation (ddof 1) of board b's T2 over its "
              "uncensored runs; boards taken as independent; a board with fewer than 2 uncensored runs gets the "
              "mean variance of the others. noise_floor = max(2.5 * se_diff, 0.005). Cross-check "
              "se_diff_run_means = sqrt(2) * sd of the run means (2 degrees of freedom).")


def sd(xs):
    return statistics.stdev(xs) if len(xs) >= 2 else None


def r6(x):
    return None if x is None else round(x, 6)


def load_run(run_id: str, folder: str, records: list, problems: list) -> dict:
    rd = ROOT / "runs/eval" / run_id / folder
    tag = f"{run_id}/{folder}"
    meta = json.loads((rd / "summary.json").read_text())["meta"]
    raw = (rd / "results.jsonl").read_bytes()
    rows = [json.loads(ln) for ln in raw.decode().splitlines() if ln.strip()]
    rec_file, rec = next(((f, r) for f, r in records if r.get("id") == run_id and r.get("suite") == folder),
                         (None, None))
    if rec is None:
        problems.append(f"{tag}: no job record")
        rec = {}
    else:
        if rec.get("status") != "done" or rec.get("rc") != 0:
            problems.append(f"{tag}: record status {rec.get('status')} rc {rec.get('rc')}")
        if rec.get("router_commit") != ROUTER_COMMIT:
            problems.append(f"{tag}: router commit {rec.get('router_commit')}")
    if meta.get("evaluator") != RELEASE or not str(meta.get("eval_commit", "")).startswith(RELEASE_COMMIT):
        problems.append(f"{tag}: evaluator {meta.get('evaluator')} at {meta.get('eval_commit')}")
    gate = meta.get("canary_gate") or {}
    if not gate or gate.get("flagged") != gate.get("total") or gate.get("false_positives"):
        problems.append(f"{tag}: canary gate {gate}")
    if meta.get("seeds") != [0]:
        problems.append(f"{tag}: seeds {meta.get('seeds')}")
    boards = {}
    for r in rows:
        b = r["board"]
        if b in boards:
            problems.append(f"{tag}: two rows for {b}")
        cpu_p = rd / b / f"s{r['seed']}" / "cpu.json"
        cpu = json.loads(cpu_p.read_text()) if cpu_p.exists() else {}
        t = r.get("tiers") or {}
        censored = r["status"] == "timeout" or cpu.get("status") == "started"
        if r["status"] == "ok" and t.get("T2_legal_completion") is None:
            problems.append(f"{tag}: {b} ok without T2")
        if r["status"] == "ok" and t.get("evaluator") != RELEASE:
            problems.append(f"{tag}: {b} scored by {t.get('evaluator')}")
        boards[b] = {"status": r["status"], "censored": censored, "input_sha256": r.get("input_sha256"),
                     "T2": None if censored else float(t.get("T2_legal_completion") or 0.0),
                     "clean": None if censored else bool(t.get("clean_pass")),
                     "T0": t.get("T0_integrity_ok"), "T1": t.get("T1_shorts"), "T3": t.get("T3_drc_errors"),
                     "runtime_s": r.get("runtime_s"), "cpu_s": cpu.get("cpu_s"), "cpu_status": cpu.get("status"),
                     "affinity": cpu.get("affinity"),
                     "capped_types": (t.get("detail") or {}).get("capped_types") or [],
                     "capped_error_types": [c for c in ((t.get("detail") or {}).get("capped_types") or [])
                                            if c in ((t.get("detail") or {}).get("error_types") or {})]}
    return {"id": run_id, "folder": folder, "dir": str(rd.relative_to(ROOT)), "meta": meta, "rec": rec,
            "rec_file": rec_file, "boards": boards, "results_sha256": hashlib.sha256(raw).hexdigest()}


def group_stats(boards: dict, names: list, n_runs: int) -> dict:
    n = len(names)
    var = {b: boards[b]["_sd"] ** 2 for b in names if boards[b]["_sd"] is not None}
    ssq = sum(var.values()) * n / len(var) if var else None  # unknown boards get the known boards' mean variance
    se = None if ssq is None else math.sqrt(2 * ssq) / n
    full = [b for b in names if not boards[b]["censored_runs"]]
    means = [sum(boards[b]["_t2"][k] for b in full) / len(full) for k in range(n_runs)] if full else []
    cleans = [sum(1 for b in full if boards[b]["_clean"][k]) for k in range(n_runs)] if full else []
    s_m = sd(means)
    top = sorted(var.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
    tot = sum(var.values())
    return {"n_boards": n, "n_boards_spread_unknown": n - len(var),
            "noisy_boards": [b for b in names if boards[b]["noisy"]],
            "clean_flip_boards": [b for b in names if boards[b]["clean_flips"]],
            "censored_boards": [b for b in names if boards[b]["censored_runs"]],
            "run_means_T2": [r6(m) for m in means], "run_clean_counts": cleans, "run_means_over_boards": len(full),
            "mean_T2_all_runs": r6(statistics.fmean(means)) if means else None,
            "se_diff": r6(se), "se_diff_run_means": None if s_m is None else r6(math.sqrt(2) * s_m),
            "noise_floor": None if se is None else r6(max(2.5 * se, 0.005)),
            "informational_se_one_run_vs_mean_of_runs":
                None if ssq is None else r6(math.sqrt((1 + 1 / n_runs) * ssq) / n),
            "informational_se_diff_if_top_board_had_no_spread":
                r6(math.sqrt(2 * max(tot - top[0][1], 0.0)) / n) if top and len(var) == n else None,
            "max_board_spread": r6(max((boards[b]["_sd"] or 0.0) for b in names)) if names else None,
            "top_variance_boards": [{"board": b, "spread": r6(math.sqrt(v)), "share_of_variance": r6(v / tot)}
                                    for b, v in top if v > 0]}


def build(label: str, records: list, problems: list) -> dict:
    folder, expected = SUITES[label]
    runs = [load_run(rid, folder, records, problems) for rid in RUN_IDS]
    names = sorted(runs[0]["boards"])
    for r in runs:
        if sorted(r["boards"]) != names or len(names) != expected:
            problems.append(f"{r['id']}/{folder}: {len(r['boards'])} rows, expected {expected}, same boards")
        if r["meta"].get("suite_sha256") != runs[0]["meta"].get("suite_sha256"):
            problems.append(f"{r['id']}/{folder}: suite sha differs")
    budget = (runs[0]["meta"].get("budget") or {}).get("wall_s_per_board")
    boards = {}
    for b in names:
        per = [r["boards"].get(b) or {"censored": True, "T2": None, "clean": None, "status": "missing"} for r in runs]
        if len({p.get("input_sha256") for p in per}) != 1:
            problems.append(f"{folder}: {b} input differs between runs")
        t2 = [p["T2"] for p in per if not p["censored"]]
        cl = [p["clean"] for p in per if not p["censored"]]
        s = sd(t2)
        flips = len(set(cl)) > 1
        boards[b] = {"group": "synthetic" if b.startswith("synth-") else "real",
                     "T2_by_run": [r6(p["T2"]) for p in per], "T2_mean": r6(statistics.fmean(t2)) if t2 else None,
                     "T2_spread": r6(s), "clean_by_run": [p["clean"] for p in per], "clean_flips": flips,
                     "noisy": bool((s or 0.0) > 0 or flips),
                     "censored_runs": [k + 1 for k, p in enumerate(per) if p["censored"]],
                     "errors": [{"run": k + 1, "status": p["status"]} for k, p in enumerate(per)
                                if p["status"] != "ok" and not p["censored"]],
                     "T0_by_run": [p.get("T0") for p in per], "T1_by_run": [p.get("T1") for p in per],
                     "T3_by_run": [p.get("T3") for p in per],
                     "runtime_s_by_run": [p.get("runtime_s") for p in per],
                     "cpu_s_by_run": [p.get("cpu_s") for p in per],
                     "capped_types_by_run": [p.get("capped_types") or [] for p in per],
                     "capped_error_types_by_run": [p.get("capped_error_types") or [] for p in per],
                     "_sd": s, "_t2": [p["T2"] for p in per], "_clean": [p["clean"] for p in per]}
    groups = {}
    for g in ("real", "synthetic"):
        gn = [b for b in names if boards[b]["group"] == g]
        if gn:
            groups[g] = group_stats(boards, gn, len(runs))
    run_rows = []
    for k, r in enumerate(runs):
        bs = r["boards"]
        rec, meta = r["rec"], r["meta"]
        cpu = [v["cpu_s"] for v in bs.values() if v["cpu_s"] is not None]
        run_rows.append({
            "run": k + 1, "id": r["id"], "dir": r["dir"], "results_sha256": r["results_sha256"],
            "job_record": r["rec_file"], "router_commit": rec.get("router_commit"),
            "started": meta.get("started"), "finished": meta.get("finished"), "rows": len(bs),
            "censored": sorted(b for b, v in bs.items() if v["censored"]),
            "errors": sorted(b for b, v in bs.items() if v["status"] != "ok" and not v["censored"]),
            "T0_failures": sum(1 for v in bs.values() if v["T0"] is False),
            "T1_total": sum((v["T1"] or 0) for v in bs.values()),
            "wall_s": rec.get("wall_s"), "cpu_s": rec.get("cpu_s"), "cpu_s_sum_of_boards": round(sum(cpu), 1),
            "cpu_json_missing": sum(1 for v in bs.values() if v["cpu_s"] is None),
            "load_start": rec.get("load_start"), "load_end": rec.get("load_end"),
            "affinity": sorted({v["affinity"] for v in bs.values() if v["affinity"]}),
            "boards_at_or_over_budget_s": sorted(b for b, v in bs.items() if budget and (v["runtime_s"] or 0) >= budget),
            "boards_with_capped_drc_types": sorted(b for b, v in bs.items() if v["capped_types"]),
            "canary_gate": meta.get("canary_gate"), "kicad_version": meta.get("kicad_version")})
    for v in boards.values():
        for key in ("_sd", "_t2", "_clean"):
            del v[key]
    capped: dict = {}
    for v in boards.values():
        for t in v["capped_types_by_run"][0]:
            capped[str(t)] = capped.get(str(t), 0) + 1
    capped_same = all(v["capped_types_by_run"][0] == c for v in boards.values() for c in v["capped_types_by_run"])
    m0 = runs[0]["meta"]
    return {"release": RELEASE, "release_commit": RELEASE_COMMIT, "eval_tree": EVAL_TREE, "suite": label,
            "suite_folder": folder, "suite_sha256": m0.get("suite_sha256"), "champion": CHAMPION,
            "router_commit": ROUTER_COMMIT, "task": "pcb-2mc", "budget": m0.get("budget"),
            "hardware": m0.get("hardware"), "n_runs": len(runs), "se_formula": SE_FORMULA,
            "floor_rule": "noise_floor = max(2.5 * se_diff, 0.005) per group (program.md, Noise floor)",
            "censor_rule": "row status timeout or cpu.json status started; listed, never scored",
            "generated_by": "scoreboard/tools/noise_e5.py", "groups": groups,
            "drc_cap": {"boards_per_capped_type_run_1": dict(sorted(capped.items())),
                        "boards_with_a_capped_type_run_1": sum(1 for v in boards.values() if v["capped_types_by_run"][0]),
                        "same_types_in_every_run": capped_same,
                        "boards_with_a_capped_error_type": sorted(
                            b for b, v in boards.items() if any(v["capped_error_types_by_run"])),
                        "capped_error_types": sorted({t for v in boards.values()
                                                      for c in v["capped_error_types_by_run"] for t in c}),
                        "t1_t2_types_capped": sorted(set(capped) & {"unconnected_items", "shorting_items",
                                                                    "clearance", "tracks_crossing"}),
                        "note": "kicad-cli lists at most 199 violations per type (499 for clearance); a capped "
                                "type that the evaluator counts as an error makes T3 a lower bound on that board"},
            "censored": [{"board": b, "runs": v["censored_runs"]} for b, v in boards.items() if v["censored_runs"]],
            "runs": run_rows, "boards": boards}


def fmt(x, nd=4):
    return "-" if x is None else f"{x:.{nd}f}"


def report(res: dict) -> str:
    out = ["# e5 noise floors: champion fr-keepout@v16, three A/A runs (pcb-2mc step 3)", "",
           f"Evaluator e5 (release commit {RELEASE_COMMIT}, eval tree {EVAL_TREE}); router commit {ROUTER_COMMIT}; "
           "seed 0, 300 s per board, one board at a time, CPUs 0-7,16-23 pinned. Built from the stored rows by "
           "scoreboard/tools/noise_e5.py; files scoreboard/noise/e5-dev-v2.json and e5-dev-v1.json.",
           "Spread = sample standard deviation of a board's T2 over the 3 runs. SE = sqrt(2 x sum of the boards' "
           "variances) / n, the SE of a difference of two single-run mean T2s. Floor = max(2.5 x SE, 0.005).", "",
           "| suite | group | boards | SE | floor | SE from run means (check) | noisy | clean flips | censored |",
           "|---|---|---|---|---|---|---|---|---|"]
    for label, d in res.items():
        for g, s in d["groups"].items():
            out.append(f"| {label} | {g} | {s['n_boards']} | {fmt(s['se_diff'], 6)} | {fmt(s['noise_floor'], 6)} | "
                       f"{fmt(s['se_diff_run_means'], 6)} | {len(s['noisy_boards'])} | "
                       f"{len(s['clean_flip_boards'])} | {len(s['censored_boards'])} |")
    out += ["", "| suite | run | id | real mean T2 | real clean | synthetic mean T2 | synthetic clean | wall s | "
                "CPU s | censored | errors | at 300 s or over |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for label, d in res.items():
        g = d["groups"]
        for k, r in enumerate(d["runs"]):
            rm, rc = g["real"]["run_means_T2"], g["real"]["run_clean_counts"]
            sy = g.get("synthetic")
            out.append(f"| {label} | {r['run']} | {r['id']} | {fmt(rm[k], 6) if rm else '-'} | "
                       f"{rc[k] if rc else '-'} of {g['real']['run_means_over_boards']} | "
                       f"{fmt(sy['run_means_T2'][k], 6) if sy else '-'} | "
                       f"{str(sy['run_clean_counts'][k]) + ' of ' + str(sy['run_means_over_boards']) if sy else '-'} | "
                       f"{r['wall_s']} | {r['cpu_s']} | {len(r['censored'])} | {len(r['errors'])} | "
                       f"{len(r['boards_at_or_over_budget_s'])} |")
    for label, d in res.items():
        noisy = [(b, v) for b, v in d["boards"].items() if v["noisy"]]
        out += ["", f"## Noisy boards, {label}: {len(noisy)} of {len(d['boards'])}", "",
                "| board | group | T2 run 1 | run 2 | run 3 | spread | clean per run |", "|---|---|---|---|---|---|---|"]
        for b, v in sorted(noisy, key=lambda kv: (-(kv[1]["T2_spread"] or 0), kv[0])):
            t = v["T2_by_run"]
            cl = "".join("-" if c is None else ("y" if c else "n") for c in v["clean_by_run"])
            out.append(f"| {b} | {v['group']} | {fmt(t[0])} | {fmt(t[1])} | {fmt(t[2])} | {fmt(v['T2_spread'])} | "
                       f"{cl}{' (flip)' if v['clean_flips'] else ''} |")
    out += ["", "## Notes", ""]
    for label, d in res.items():
        for g, s in d["groups"].items():
            top = s["top_variance_boards"]
            if not top:
                out.append(f"- {label} {g}: no board moved; 2.5 x SE = 0, so the floor is the 0.005 minimum.")
                continue
            out.append(f"- {label} {g}: 2.5 x SE = {fmt(2.5 * s['se_diff'], 6)}, so the floor is "
                       f"{'the 0.005 minimum' if s['noise_floor'] == 0.005 else fmt(s['noise_floor'], 6)}. "
                       f"{top[0]['board']} carries {100 * top[0]['share_of_variance']:.0f} percent of the variance; "
                       f"with no spread on it the SE would be "
                       f"{fmt(s['informational_se_diff_if_top_board_had_no_spread'], 6)}. One run against the mean "
                       f"of the 3 runs has SE {fmt(s['informational_se_one_run_vs_mean_of_runs'], 6)} "
                       "(informational; the floor uses the two-single-run SE).")
        loads = "; ".join(f"run {r['run']} {r['load_start'][1]} to {r['load_end'][1]}" for r in d["runs"])
        out.append(f"- {label} machine load (5-minute average at the start and end of each run; the job had 16 "
                   f"pinned CPUs): {loads}. No run is dropped for load: no board hit the time cap.")
        c = d["drc_cap"]
        types = ", ".join(f"{t} {n}" for t, n in c["boards_per_capped_type_run_1"].items())
        out.append(f"- {label} KiCad DRC report cap reached on {c['boards_with_a_capped_type_run_1']} boards "
                   f"(boards per type: {types}); the same types in every run: "
                   f"{'yes' if c['same_types_in_every_run'] else 'no'}. Unconnected, short, clearance or crossing "
                   f"types capped: {', '.join(c['t1_t2_types_capped']) or 'none'} (so T1, T2 and the floors are "
                   f"{'AFFECTED' if c['t1_t2_types_capped'] else 'not affected'}). Capped types counted as errors: "
                   f"{', '.join(c['capped_error_types']) or 'none'} on {len(c['boards_with_a_capped_error_type'])} "
                   "boards, where T3 is a lower bound.")
    allr = [r for d in res.values() for r in d["runs"]]
    out += ["- Runs per job: dev-v2 runs 1-3 and dev-v1 run 1 in job e5-aa-j1-20261009-154227; dev-v1 runs 2-3 in "
            "job e5-aa-j2-20261009-200350, interleaved with plain Freerouting 2.4.1 runs. Over the "
            f"{len(allr)} runs: canary gate flagged {sum(r['canary_gate']['flagged'] for r in allr)} of "
            f"{sum(r['canary_gate']['total'] for r in allr)}, T0 failures {sum(r['T0_failures'] for r in allr)}, "
            f"shorts {sum(r['T1_total'] for r in allr)}, error rows {sum(len(r['errors']) for r in allr)}, censored "
            f"{sum(len(r['censored']) for r in allr)}, boards at or over 300 s "
            f"{sum(len(r['boards_at_or_over_budget_s']) for r in allr)}, boards without cpu.json "
            f"{sum(r['cpu_json_missing'] for r in allr)}.",
            "- Not kept (open, E0): the runs keep each board's routed file and tier vector (results.jsonl) but not "
            "its KiCad DRC JSON; eval/drc.py writes it to a temporary folder.",
            "- Not in this report: the champion rows and the plain Freerouting 2.4.1 rows (pcb-2mc step 4), v20's "
            "verdict (pcb-wfb step 2), Freerouting 2.5.0 (pcb-14j). No hidden-test run."]
    return "\n".join(out) + "\n"


def main() -> int:
    check = "--check" in sys.argv[1:]
    records = []
    for f in RECORDS:
        for r in json.loads((HERE / f).read_text()).get("runs", []):
            records.append((f"runs/referee/e5-aa/{f}", r))
    problems: list = []
    res = {label: build(label, records, problems) for label in SUITES}
    short = {"problems": problems[:10], "n_problems": len(problems), "written": []}
    for label, d in res.items():
        short[label] = {g: {"n": s["n_boards"], "se": s["se_diff"], "floor": s["noise_floor"],
                            "se_run_means": s["se_diff_run_means"], "noisy": len(s["noisy_boards"]),
                            "flips": len(s["clean_flip_boards"]), "censored": len(s["censored_boards"]),
                            "run_means": s["run_means_T2"], "clean": s["run_clean_counts"]}
                        for g, s in d["groups"].items()}
    if not problems and not check:
        (ROOT / "scoreboard/noise").mkdir(parents=True, exist_ok=True)
        for label, d in res.items():
            p = ROOT / f"scoreboard/noise/{RELEASE}-{label}.json"
            p.write_text(json.dumps(d, indent=1) + "\n")
            short["written"].append(str(p.relative_to(ROOT)))
        (ROOT / REPORT).write_text(report(res))
        short["written"].append(REPORT)
    print(json.dumps(short))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
