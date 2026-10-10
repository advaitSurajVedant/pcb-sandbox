#!/usr/bin/env python3
"""e6 noise floors from the three A/A runs of fr-keepout@v21 (pcb-npg step 2; program.md "Plateau and pivot rules").

usage: uv run python scoreboard/tools/noise_e6.py [--check]

Reads runs/eval/fr-keepout@v21-e6-aa{1,2,3}/{dev-v2,dev}/ (results.jsonl, summary.json, per-board cpu.json) and the
job record runs/referee/e6-aa/job1-record.json. Writes scoreboard/noise/e6-dev-v2.json, scoreboard/noise/e6-dev-v1.json
and scoreboard/reports/2026-10-10-e6-noise-floor.md (--check: writes nothing). Reads only stored rows: nothing is
routed or re-scored. The output carries only the runs' own stored times, so a rerun writes the same bytes.

The arithmetic (spread, censoring, SE, floor, DRC-cap flags) is scoreboard/tools/noise_e5.py, unchanged and decided
before these rows existed: this script loads a private copy of that module under the e6 names and adds
  1. a check of every run against the evaluator's own rules: eval/compare.aggregate of the rows equals the run's
     stored summary aggregate, and eval/compare.board_value gives each board the T2 and clean status used here;
  2. error rows and T0 failures by the evaluator's rule (flag "error" or "copy", T0 not true), each with its message,
     and stop_before_step_3 (true if there is one);
  3. per board and run the wall time, CPU time, start, end and 1-minute load from cpu.json, so that a spread can be
     read against load;
  4. what ran beside each run on the other CPUs (BESIDE: times from the bd notes on pcb-npg and runs/state/load.tsv,
     not measured here) and how the boards that ran in those minutes compare between the runs. No number of the
     floor depends on 3 or 4.
An evaluator error row (row status ok, no T2) is a problem of the core: it is printed with its message and nothing
is written. Prints one JSON line. Exit 1 and no files if a check fails.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]  # the evaluator's code comes from here
ROOT = REPO                                 # run folders and outputs (tests move this one only)
sys.path.insert(0, str(REPO))
from eval import compare  # noqa: E402

RELEASE = "e6"
RELEASE_COMMIT = "cce1b7c"  # eval/RELEASES e6 release commit = the job worktree's HEAD = each run's eval_commit
EVAL_TREE = "cce1b7c"
CHAMPION = "fr-keepout@v21"
ROUTER_COMMIT = "f5d8428"
RUN_IDS = ["fr-keepout@v21-e6-aa1", "fr-keepout@v21-e6-aa2", "fr-keepout@v21-e6-aa3"]
SUITES = {"dev-v2": ("dev-v2", 56), "dev-v1": ("dev", 97)}  # label -> (run_suite folder, expected rows)
RECORD_DIR = "runs/referee/e6-aa"
RECORDS = ["job1-record.json"]
JOB = "e6-aa-j1-20261010-094152"
TASK = "pcb-npg"
REPORT = "scoreboard/reports/2026-10-10-e6-noise-floor.md"
GENERATED_BY = "scoreboard/tools/noise_e6.py (arithmetic: scoreboard/tools/noise_e5.py)"
RELEASE_FILES = ["eval/compare.py"]
AGG_KEYS = ("n", "mean_T2", "clean_pass_rate", "T0_failures", "total_T1")
JOB_CPUS = "0-7,16-23"
OTHER_CPUS = "8-15,24-31"
# What ran beside the job on the other CPUs. Times are those of the notes, not measured by this script.
BESIDE = [
    {"run": 1, "from": "2026-10-10T10:08:00", "to": "2026-10-10T10:41:41", "routing": True,
     "what": "routing by two cycle steps: the builder about 10:08 to 10:28:20 (9 boards, one at a time), then the "
             "Referee 10:30:54 to 10:41:41 (pcb-6wn step 1: 36 board runs, jobs 4, highest 1-minute load 6.4 on "
             "the whole machine)",
     "source": "bd notes on pcb-npg (Referee c20261010-092044 and later; lead PLAN c20261010-160200)"},
    {"run": 2, "from": "2026-10-10T12:38:00", "to": "2026-10-10T12:49:25", "routing": False,
     "what": "no routing: the Referee's grid packer on the 35 place-v1 boards twice, KiCad DRC on 27 boards, and "
             "pytest eval 12:46:35 to 12:49:25 (pcb-n03 step 2c-2a)",
     "source": "bd note on pcb-npg (Referee c20261010-122653)"},
    {"run": 3, "from": "2026-10-10T13:39:53", "to": "2026-10-10T13:50:53", "routing": False,
     "what": "no cycle step ran beside run 3. runs/state/load.tsv (first line 13:06:53, so run 3 only) has the "
             "other CPUs at 1 to 3 percent busy but for its line of 13:50:53: CPU 11 at 8 percent and CPU 27 at "
             "22 percent over the 11 minutes before it; cause not checked",
     "source": "runs/state/load.tsv lines 13:39:53 and 13:50:53; lead REVIEW c20261010-144258"},
]


def load_core():
    """A private copy of noise_e5.py with the e6 names (the module that test_noise_e5 imports stays as it is)."""
    spec = importlib.util.spec_from_file_location("_noise_core_e6", Path(__file__).with_name("noise_e5.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.ROOT, m.RELEASE, m.RELEASE_COMMIT, m.EVAL_TREE = ROOT, RELEASE, RELEASE_COMMIT, EVAL_TREE
    m.CHAMPION, m.ROUTER_COMMIT, m.RUN_IDS, m.SUITES = CHAMPION, ROUTER_COMMIT, list(RUN_IDS), dict(SUITES)
    return m


def evaluator_view(run_id: str, folder: str, problems: list) -> dict:
    """The run as the evaluator sees it: stored aggregate checked, per board T2, clean, T0, flags and message."""
    rd = ROOT / "runs/eval" / run_id / folder
    tag = f"{run_id}/{folder}"
    summary = json.loads((rd / "summary.json").read_text())
    rows = [json.loads(ln) for ln in (rd / "results.jsonl").read_text().splitlines() if ln.strip()]
    stored, agg = summary.get("aggregate") or {}, compare.aggregate(rows)
    for key in AGG_KEYS:
        a, s = agg.get(key), stored.get(key)
        if a is None or s is None or abs(a - s) > 1e-9:
            problems.append(f"{tag}: aggregate {key} recomputed {a}, stored {s}")
    by_board = {r["board"]: r for r in rows}
    boards = {}
    for b, trs in compare.group_rows(rows).items():
        v, row = compare.board_value(trs), by_board[b]
        t = row.get("tiers") or {}
        cpu_p = rd / b / f"s{row['seed']}" / "cpu.json"
        cpu = json.loads(cpu_p.read_text()) if cpu_p.exists() else {}
        sdir = cpu_p.parent
        boards[b] = {"T2": float(v["T2"] or 0.0), "clean": v["clean"] == 1.0, "T0": bool(v["T0"]),
                     "flags": v["flags"], "status": row["status"],
                     "error": row["status"] != "ok" or bool({"error", "copy"} & set(v["flags"])),
                     "message": (t.get("detail") or {}).get("error") or row.get("error"),
                     "wall_s": cpu.get("wall_s"), "started": cpu.get("started"), "finished": cpu.get("finished"),
                     "load1_start": (cpu.get("load_start") or [None])[0],
                     "load1_end": (cpu.get("load_end") or [None])[0],
                     "drc_json_kept": sdir.is_dir() and any("drc" in p.name.lower() for p in sdir.iterdir())}
    return {"meta": summary["meta"], "boards": boards, "aggregate": agg}


def odd_one_out(d: dict, names: list, k: int) -> list:
    """Boards of names where run k differs from the other runs in T2 or clean status and the other runs agree."""
    others = [j for j in range(d["n_runs"]) if j != k]
    out = []
    for b in names:
        v = d["boards"][b]
        key = [(v["T2_by_run"][j], v["clean_by_run"][j]) for j in range(d["n_runs"])]
        if others and len({key[j] for j in others}) == 1 and key[k] != key[others[0]]:
            out.append(b)
    return out


def beside_rows(d: dict) -> list:
    """Per BESIDE entry: the boards of this suite that ran in those minutes of that run, compared across the runs."""
    out = []
    for w in BESIDE:
        k = w["run"] - 1
        if k >= d["n_runs"]:
            continue
        inside = [b for b, v in d["boards"].items()
                  if v["started_by_run"][k] and v["finished_by_run"][k]
                  and v["started_by_run"][k] <= w["to"] and v["finished_by_run"][k] >= w["from"]]
        outside = [b for b in d["boards"] if b not in inside]

        def differs(b, j):
            v = d["boards"][b]
            return v["T2_by_run"][k] != v["T2_by_run"][j] or v["clean_by_run"][k] != v["clean_by_run"][j]

        others = [j for j in range(d["n_runs"]) if j != k]
        diff = [b for b in inside if any(differs(b, j) for j in others)]
        alone = odd_one_out(d, inside, k)

        def tot(key, names):
            vals = [[d["boards"][b][key][j] for b in names] for j in range(d["n_runs"])]
            return [None if any(x is None for x in col) else round(sum(col), 3) for col in vals]

        n = len(inside)
        out.append({**w, "cpus": OTHER_CPUS, "boards_in_window": inside,
                    "mean_T2_by_run": [round(x / n, 6) if n and x is not None else None
                                       for x in tot("T2_by_run", inside)],
                    "clean_by_run": [sum(1 for b in inside if d["boards"][b]["clean_by_run"][j])
                                     for j in range(d["n_runs"])],
                    "wall_s_by_run": tot("wall_s_by_run", inside), "cpu_s_by_run": tot("cpu_s_by_run", inside),
                    "boards_where_this_run_differs_from_another": diff,
                    "boards_where_this_run_alone_differs": [
                        {"board": b, "T2_by_run": d["boards"][b]["T2_by_run"],
                         "clean_by_run": d["boards"][b]["clean_by_run"]} for b in alone],
                    "boards_where_each_run_alone_differs_count": [len(odd_one_out(d, inside, j))
                                                                  for j in range(d["n_runs"])],
                    "noisy_in_window": sum(1 for b in inside if d["boards"][b]["noisy"]),
                    "noisy_outside_window": sum(1 for b in outside if d["boards"][b]["noisy"]),
                    "boards_outside_window": len(outside)})
    return out


def build(label: str, records: list, problems: list) -> dict:
    core = load_core()
    d = core.build(label, records, problems)
    folder = SUITES[label][0]
    views = [evaluator_view(rid, folder, problems) for rid in RUN_IDS]
    d["task"], d["generated_by"], d["job"] = TASK, GENERATED_BY, JOB
    for key in ("wall_s", "started", "finished", "load1_start", "load1_end"):
        for b, v in d["boards"].items():
            v[f"{key}_by_run"] = [(vw["boards"].get(b) or {}).get(key) for vw in views]
    listed = []
    for k, vw in enumerate(views):
        tag = f"{RUN_IDS[k]}/{folder}"
        d["runs"][k]["eval_commit"] = vw["meta"].get("eval_commit")
        d["runs"][k]["evaluator"] = vw["meta"].get("evaluator")
        d["runs"][k]["boards_with_kept_drc_json"] = sum(1 for e in vw["boards"].values() if e["drc_json_kept"])
        d["runs"][k]["aggregate_checked"] = {key: vw["aggregate"].get(key) for key in AGG_KEYS}
        if sorted(vw["boards"]) != sorted(d["boards"]):
            problems.append(f"{tag}: the evaluator's board list differs")
        for b, e in vw["boards"].items():
            v = d["boards"].get(b)
            if v is None:
                continue
            censored = (k + 1) in v["censored_runs"]
            if not censored and (v["T2_by_run"][k] != round(e["T2"], 6) or v["clean_by_run"][k] != e["clean"]):
                problems.append(f"{tag}: {b} T2/clean {v['T2_by_run'][k]}/{v['clean_by_run'][k]} here, "
                                f"{e['T2']}/{e['clean']} by eval/compare.board_value")
            if not censored and (e["error"] or not e["T0"]):
                listed.append({"run": k + 1, "id": RUN_IDS[k], "board": b,
                               "kind": "error row" if e["error"] else "T0 failure", "status": e["status"],
                               "flags": e["flags"], "T0": e["T0"], "message": e["message"]})
        if not d["censored"]:
            mean = sum(v["T2_by_run"][k] for v in d["boards"].values()) / len(d["boards"])
            if abs(mean - vw["aggregate"]["mean_T2"]) > 1e-6:
                problems.append(f"{tag}: mean T2 of the file's boards {mean} against {vw['aggregate']['mean_T2']}")
    d["error_rows_and_T0_failures"] = listed
    d["stop_before_step_3"] = bool(listed)
    d["beside"] = beside_rows(d)
    for b, v in d["boards"].items():
        v["ran_in_beside_window_of_runs"] = [w["run"] for w in d["beside"] if b in w["boards_in_window"]]
    return d


def fmt(x, nd=4):
    return "-" if x is None else f"{x:.{nd}f}"


def tri(vals, nd=1):
    return " / ".join("-" if x is None else (f"{x:.{nd}f}" if isinstance(x, float) else str(x)) for x in vals)


def yn(vals):
    return "".join("-" if c is None else ("y" if c else "n") for c in vals)


def report(res: dict) -> str:
    allr = [r for d in res.values() for r in d["runs"]]
    commits = sorted({str(r["eval_commit"]) for r in allr})
    out = [f"# {RELEASE} noise floors: {CHAMPION}, three A/A runs ({TASK} step 2)", "",
           f"A measurement: no verdict on any version, no hidden-test run, scoreboard/champions.json not changed "
           f"(the bar and the champion file are {TASK} step 3).",
           f"Evaluator {RELEASE}; eval_commit of the {len(allr)} runs: {', '.join(commits)} (release commit "
           f"{RELEASE_COMMIT}; the runs import eval from the job's worktree at that commit); router commit "
           f"{ROUTER_COMMIT}; seed 0, 300 s per board, one board at a time, CPUs {JOB_CPUS} pinned; job {JOB}. "
           f"Built from the stored rows by scoreboard/tools/noise_e6.py; files scoreboard/noise/{RELEASE}-dev-v2.json "
           f"and {RELEASE}-dev-v1.json.",
           "Spread = sample standard deviation of a board's T2 over the 3 runs. SE = sqrt(2 x sum of the boards' "
           "variances) / n, the SE of a difference of two single-run mean T2s. Floor = max(2.5 x SE, 0.005). The "
           "formula is the e5 one (scoreboard/tools/noise_e5.py), fixed before these rows were read.", "",
           "| suite | group | boards | mean T2 of the 3 runs | SE | 2.5 x SE | floor | SE from run means (check) | "
           "noisy | clean flips | censored |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for label, d in res.items():
        for g, s in d["groups"].items():
            out.append(f"| {label} | {g} | {s['n_boards']} | {fmt(s['mean_T2_all_runs'], 6)} | "
                       f"{fmt(s['se_diff'], 6)} | {fmt(None if s['se_diff'] is None else 2.5 * s['se_diff'], 6)} | "
                       f"{fmt(s['noise_floor'], 6)} | {fmt(s['se_diff_run_means'], 6)} | {len(s['noisy_boards'])} | "
                       f"{len(s['clean_flip_boards'])} | {len(s['censored_boards'])} |")
    out += ["", "| suite | run | id | real mean T2 | real clean | synthetic mean T2 | synthetic clean | wall s | "
                "CPU s | censored | errors | T0 failures | at 300 s or over |",
            "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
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
                       f"{r['T0_failures']} | {len(r['boards_at_or_over_budget_s'])} |")
    listed = [e for d in res.values() for e in d["error_rows_and_T0_failures"]]
    out += ["", f"## Error rows and T0 failures (the evaluator's rule): {len(listed)}", ""]
    for label, d in res.items():
        for e in d["error_rows_and_T0_failures"]:
            out.append(f"- {label} run {e['run']} {e['board']}: {e['kind']}, status {e['status']}, flags "
                       f"{e['flags']}, message: {e['message']}")
    out.append("None in the 6 runs: step 3 is not held back by this rule." if not listed else
               "STOP before step 3: the lead reads these rows first.")
    for label, d in res.items():
        noisy = [(b, v) for b, v in d["boards"].items() if v["noisy"]]
        out += ["", f"## Noisy boards, {label}: {len(noisy)} of {len(d['boards'])}", "",
                "| board | group | T2 run 1 | run 2 | run 3 | spread | clean per run | wall s run 1 / 2 / 3 | "
                "CPU s run 1 / 2 / 3 | ran in the beside window of run |", "|---|---|---|---|---|---|---|---|---|---|"]
        for b, v in sorted(noisy, key=lambda kv: (-(kv[1]["T2_spread"] or 0), kv[0])):
            t = v["T2_by_run"]
            out.append(f"| {b} | {v['group']} | {fmt(t[0])} | {fmt(t[1])} | {fmt(t[2])} | {fmt(v['T2_spread'])} | "
                       f"{yn(v['clean_by_run'])}{' (flip)' if v['clean_flips'] else ''} | "
                       f"{tri(v['wall_s_by_run'])} | {tri(v['cpu_s_by_run'])} | "
                       f"{', '.join(str(k) for k in v['ran_in_beside_window_of_runs']) or '-'} |")
    out += ["", f"## What ran beside each run (CPUs {OTHER_CPUS}; the job had {JOB_CPUS})", "",
            "Times are those of the notes named, not measured by this script. No number above is changed for "
            "anything in this section: the floors come from all 3 runs."]
    for w in BESIDE:
        out += ["", f"Run {w['run']}, {w['from'][11:]} to {w['to'][11:]}: {w['what']}. Source: {w['source']}."]
        for label, d in res.items():
            x = next((e for e in d["beside"] if e["run"] == w["run"] and e["from"] == w["from"]), None)
            if x is None or not x["boards_in_window"]:
                out.append(f"- {label}: no board of run {w['run']} ran in those minutes.")
                continue
            n = len(x["boards_in_window"])
            out.append(f"- {label}: {n} boards of run {w['run']} ran in those minutes. Over these {n} boards, by "
                       f"run 1 / 2 / 3: mean T2 {tri(x['mean_T2_by_run'], 6)}; clean {tri(x['clean_by_run'])}; "
                       f"wall s {tri(x['wall_s_by_run'])}; CPU s {tri(x['cpu_s_by_run'])}. Noisy: "
                       f"{x['noisy_in_window']} of these {n}, {x['noisy_outside_window']} of the other "
                       f"{x['boards_outside_window']}.")
            alone = x["boards_where_this_run_alone_differs"]
            names = "; ".join(f"{a['board']} (T2 {tri(a['T2_by_run'], 4)}, clean {yn(a['clean_by_run'])})"
                              for a in alone)
            out.append(f"- {label}, RUN {w['run']} AGAINST THE OTHER TWO on these {n} boards: run {w['run']} differs "
                       f"from another run in T2 or clean status on "
                       f"{len(x['boards_where_this_run_differs_from_another'])}; it alone differs (the other two "
                       f"agree) on {len(alone)}{': ' + names if alone else ''}. On the same {n} boards, the count "
                       f"of boards where run 1 / 2 / 3 is the one that alone differs: "
                       f"{tri(x['boards_where_each_run_alone_differs_count'])}.")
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
        over = sum(len(r["boards_at_or_over_budget_s"]) for r in d["runs"])
        cens = sum(len(r["censored"]) for r in d["runs"])
        out.append(f"- {label} machine load (5-minute average at the start and end of each run; the job had 16 "
                   f"pinned CPUs): {loads}. Censored rows (killed at the wall cap): {cens}; rows at or over 300 s: "
                   f"{over}. No run is dropped for load.")
        c = d["drc_cap"]
        types = ", ".join(f"{t} {n}" for t, n in c["boards_per_capped_type_run_1"].items())
        out.append(f"- {label} KiCad DRC report cap reached on {c['boards_with_a_capped_type_run_1']} boards "
                   f"(boards per type in run 1: {types or 'none'}); the same types in every run: "
                   f"{'yes' if c['same_types_in_every_run'] else 'no'}. Unconnected, short, clearance or crossing "
                   f"types capped: {', '.join(c['t1_t2_types_capped']) or 'none'} (so T1, T2 and the floors are "
                   f"{'AFFECTED' if c['t1_t2_types_capped'] else 'not affected'}). Capped types counted as errors: "
                   f"{', '.join(c['capped_error_types']) or 'none'} on {len(c['boards_with_a_capped_error_type'])} "
                   "boards, where T3 is a lower bound.")
        e5p = ROOT / f"scoreboard/noise/e5-{label}.json"
        if e5p.exists():
            e5 = json.loads(e5p.read_text())
            was = "; ".join(f"{g} SE {fmt(s['se_diff'], 6)}, floor {fmt(s['noise_floor'], 6)}, "
                            f"{len(s['noisy_boards'])} noisy" for g, s in e5["groups"].items())
            out.append(f"- {label} under e5 with {e5['champion']} (another version and release: shown, not "
                       f"compared): {was}.")
    kept = sum(r["boards_with_kept_drc_json"] for r in allr)
    out += [f"- Checks over the {len(allr)} runs: each run's rows give its stored summary aggregate through "
            f"eval/compare.aggregate ({', '.join(AGG_KEYS)}) and each board's T2 and clean status through "
            f"eval/compare.board_value; canary gate flagged {sum(r['canary_gate']['flagged'] for r in allr)} of "
            f"{sum(r['canary_gate']['total'] for r in allr)}; T0 failures {sum(r['T0_failures'] for r in allr)}, "
            f"shorts {sum(r['T1_total'] for r in allr)}, error rows {sum(len(r['errors']) for r in allr)}, censored "
            f"{sum(len(r['censored']) for r in allr)}, boards at or over 300 s "
            f"{sum(len(r['boards_at_or_over_budget_s']) for r in allr)}, boards without cpu.json "
            f"{sum(r['cpu_json_missing'] for r in allr)}.",
            f"- E0: board folders with a kept KiCad DRC JSON: {kept} of {sum(r['rows'] for r in allr)}. The runs "
            "keep each board's routed file and tier vector (results.jsonl)"
            f"{'; the DRC JSON is not kept (open since e5, pcb-eur).' if not kept else '.'}",
            f"- Not in this report: the champion rows (bar), the reference rows under {RELEASE} and "
            f"scoreboard/champions.json ({TASK} step 3); any candidate's verdict."]
    return "\n".join(out) + "\n"


def main() -> int:
    check = "--check" in sys.argv[1:]
    records = []
    for f in RECORDS:
        for r in json.loads((ROOT / RECORD_DIR / f).read_text()).get("runs", []):
            records.append((f"{RECORD_DIR}/{f}", r))
    problems: list = []
    if subprocess.run(["git", "diff", "--quiet", RELEASE_COMMIT, "--", *RELEASE_FILES], cwd=REPO).returncode != 0:
        problems.append(f"{RELEASE_FILES} differ from the release commit {RELEASE_COMMIT} (or git failed)")
    res = {label: build(label, records, problems) for label in SUITES}
    short = {"problems": problems[:10], "n_problems": len(problems), "written": [],
             "stop_before_step_3": any(d["stop_before_step_3"] for d in res.values()),
             "error_rows_and_T0_failures": [e for d in res.values() for e in d["error_rows_and_T0_failures"]][:10]}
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
