#!/usr/bin/env python3
"""The verdict on a candidate scored against a multi-run champion bar, after the one re-run of its changed boards
(pcb-wfb step 3: fr-keepout@v20, router f1ef758; pcb-pfo step 3: fr-keepout@v21, router f5d8428; both under e5
against the bar of fr-keepout@v16 on dev-v2 and dev-v1). CFGS holds one block per candidate; --cfg picks it.

Routes nothing and scores nothing: it reads the stored first run, the stored re-run, the merged champion rows and
the published bar and noise files, merges first run + re-run into runs/eval/<final id>/<suite>/summary.json and
writes the report (json + md, the draft's two rule texts copied unchanged) and the evaluated.txt line.

Definitions, written before any re-run row was read (the bead's PAIRING and RE-RUN RULE texts are in the report
draft and win over this text; program.md, Plateau and pivot rules, Gain):
- A run's values on a board = eval.compare.board_value of that one row (release eval): T0, clean (== 1.0), T1, T3.
  T2 of a row = its T2, 0 for an error row (as eval.compare.aggregate and the champion bar count it).
- Use: a re-run board's candidate T2 = the mean of its two runs; every other board keeps its first run.
- threshold(board) = max(0.03, 3 x the board's v16 spread in the bar file). rise: T2 - bar T2 > threshold in EVERY
  run the board has; fall: < -threshold in every run. became clean: v16 clean in 0 of its runs and the candidate
  clean in every run; became unclean: v16 clean in all its runs and the candidate clean in none. A board with one
  candidate run cannot show any of these (it would have been re-run); the tool stops if one does.
- Gain rules, on the deciding suite's real boards (dev-v2, 56 boards; STATUS: dev-v2 promotes, dev-v1 guards):
  rule 1: mean Use T2 - bar mean >= max(real noise floor, min(0.01, (1 - bar mean) / 4));
  rule 2: 2 or more boards became clean and none became unclean;
  rule 3: a re-run board with T2 - bar T2 >= 0.10 in both runs, and no board with a fall.
  never a gain: a board of either suite, real or synthetic, whose bar has no T0 failure (no shorts) and that has a
  T0 failure (a short) in either candidate run; or dev-v1's synthetic mean Use T2 below the bar mean by more than
  the synthetic noise floor. line_gain = yes if a rule holds and no "never" item does.
  The same three rules on dev-v1's 7 real boards are printed as information; they do not decide.
- Rule A: eval.compare.decide as released, A = first run + re-run rows, B = the three champion runs' rows, role
  from the run meta (dev-v2 "dev", dev-v1 "guard"). Overall: "promote, pending hidden test" only if dev-v2 says
  promote and dev-v1 does not say reject; otherwise dev-v2's decision (or "no promote: guard suite rejects").
  decide() takes a board with an error row as T2 = 0 whatever its other row says; line_gain's mean takes the mean
  of the two rows. Each keeps its own answer.
- "Without the error boards": both verdicts recomputed with those boards dropped from A and B. Arithmetic only,
  not a verdict. v20: the one board the lead named before the re-run (CFG error_board), then every board with an
  error row. v21 (CFG error_board None): the boards are derived from the rows, every board with an evaluator
  error row in either run; with no such board the line says so and equals the verdict.
- Load window (v21, CFG window; written 2026-10-10 before any -rr or -win row was opened). The window boards are
  the list in the window file (file times only). A window board's second row = its -rr row if it was re-run,
  else its row of the window run (-win). Window rows never enter the merge, the changed list or the verdict.
  Line (4), "with each window board's second row alone in place of its verdict value": on the deciding suite each
  window board has ONE row, its second row; rise, fall, became clean, became unclean and the rule-3 rise of 0.10
  are read from that one row; every other board keeps its verdict rows. line_gain is recomputed on these entries;
  rule A is decide() with A = the merged rows in which each window board's rows are replaced by its second row
  (same position, same meta) and B unchanged; the other suite keeps its decision. Line (4) "differs" from the
  verdict if its line_gain verdict (yes or no) or its rule A overall text differs. Arithmetic only, not a verdict.
- Load beside the re-run job: rate = (lead's pressure total - the total at launch) / minutes between them; above
  CFG pressure.limit the report says "CPU contention beside the re-run job, time not known". The Referee's own
  later reading is printed and held against no limit.
- v20 table (informational, v20's verdict stands): for the boards of v20's changed list, the bar T2, v20's T2
  (mean of its rows in v20's final summary, error row = 0) and v21's Use T2.
CFG reading is the only text written after the numbers were seen.

Checks (any failure: nothing is written, exit 1): release eval/ clean at the release commit; re-run job record done,
rc 0, 0 censored, rows = boards; the re-run returned exactly the boards the re-run rule calls changed (recomputed
here from the first run and the bar); canary gate, eval_commit, same-condition fields, seeds and input sha256 equal
to the first run; first-run summaries unchanged since the changed list was written; merged champion rows equal the
bar file and champions.json sha256s; the draft holds both rule texts; with a window: the window run returned exactly
the window boards that were not re-run, under the same conditions.

Usage: uv run python scoreboard/tools/verdict_rerun.py --eval-root runs/wt/<release worktree> [--cfg v20|v21]
       [--check] [--expect <stored stdout json>] [--out-summary <file>]
       (--check runs every check and computation, writes nothing and prints no score; --expect writes nothing and
       prints only whether the summary equals a stored one, key by key)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

MAIN = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(MAIN / "scoreboard/tools"))
import bar_pairing as BP  # noqa: E402

SUITES = [{"sv": "dev-v2", "folder": "dev-v2", "decides": True}, {"sv": "dev-v1", "folder": "dev", "decides": False}]

READING_V20 = [
    "line_gain is no and rule A is reject, and one thing decides both: an evaluator error row ('legal-completion "
    "pruning did not converge': more than 30 prune rounds, MAX_PRUNE_ROUNDS = 30 at eval/metrics.py:40 of the "
    "release) on two dev-v2 boards, each in one of its two runs. By the re-run rule a T0 failure in either run "
    "counts; decide() takes both boards as T0 failures with T2 = 0, so condition 1 fails, and condition 2 fails "
    "too (T2 interval from -0.054).",
    "The error row is not one board's property. pcbench__NRC2016_usb_sio had it in the first run and scored T2 "
    "0.8795 in the re-run after 29 rounds (111 copper items deleted); pcbench__4_digit_hex_display scored 0.9630 in "
    "the first run after 25 rounds and had the error in the re-run. Neither row is an integrity failure or a "
    "short (T0_integrity_ok true; T1 is not measured on an error row). v16 has no error row in its 459 rows.",
    "v20 runs close to the cap where v16 does not: 7 of v20's 68 dev-v2 rows were scored after 20 or more rounds "
    "(6 boards, one at exactly 30) and 2 more are the error rows, against 1 of v16's 168 rows (most 25). A "
    "further run of v20 could put the error row on another board; this was not tested (no second re-run).",
    "Gain rules on dev-v2's 56 real boards, rows counted as e5 counts them: rule 1 no (+0.0066, needed +0.0100); "
    "rule 2 yes (3 boards clean in both runs that v16 never had clean: SynthDrumTrigger, cat-trainer, mini-whip; "
    "none became unclean); rule 3 yes (4 boards up by 0.10 or more in both runs: bypass_crossmix, cat-trainer, "
    "esp-leipa, mearm-base; no board down in both runs). The two new T0 failures overrule them.",
    "Arithmetic only, not a verdict: without NRC2016 alone nothing changes (the 4_digit board keeps its error "
    "row). Without both boards line_gain would be yes by all three rules (+0.0171 on 54 boards, needed +0.0100) "
    "and rule A would be promote on dev-v2 (T2 interval from +0.0078), pending the hidden test. The second "
    "variant was added after the numbers were seen.",
    "Two first-run changes were not confirmed by the re-run and count for nothing: hm-mod-rpi-rtc (clean, then T2 "
    "0.9787 and not clean) and wavegen (0.8904, then 0.8699, inside its threshold). Of the 13 re-run boards, 9 have "
    "the same T2 in both runs and 4 differ (these two and the two error boards).",
    "Guard suite dev-v1 holds: 3 boards win on T2 (pi-interface 0.60 to 1.00 in both runs), none loses; synthetic "
    "mean +0.0005; no T0 or T1 failure. 'inconclusive' is the most a guard suite can say.",
    "Lower tiers: 4 dev-v2 boards that tie on T0 to T2 have more DRC errors (T3) under v20; 12 of 56 dev-v2 boards "
    "and 19 of 97 dev-v1 boards tie through T3 and lose on runtime (the 12 re-run dev-v2 boards: 969 s in the first "
    "run, 888 s in the re-run, 759 s for v16's mean). Runtime does not gate here. No new track under 0.1 mm.",
    "No promote decision, so no hidden-test run (0 of 4 used) and no change to scoreboard/champions.json: "
    "fr-keepout@v16 stays the champion and the bar. Whether v20 becomes the line's best by the Best rule is the "
    "lead's ledger (comms/plans/methods.md); how an error row should count is the human's decision by RFC (pcb-bmg).",
]

READING_V21 = [
    "line_gain is yes by all three Gain rules and rule A says promote on dev-v2 while the guard suite holds: "
    "'promote, pending hidden test'. Nothing is applied here: scoreboard/champions.json is unchanged and "
    "fr-keepout@v16 stays the champion and the bar until the hidden test answers 'not worse' (task pcb-t4e, "
    "0 of 4 monthly runs used).",
    "Gain rules on dev-v2's 56 real boards: rule 1 yes (mean T2 0.9515 against 0.9302, +0.0212 where +0.0100 was "
    "needed; the first run alone had 0.9529); rule 2 yes (3 boards clean in both runs that v16 never had clean: "
    "SynthDrumTrigger, cat-trainer, mini-whip; none became unclean); rule 3 yes (4 boards up by 0.10 or more in "
    "both runs: NRC2016, bypass_crossmix, cat-trainer, esp-leipa). 8 boards are above the bar by more than their "
    "threshold in both runs; no board is below the bar by more than its threshold in any run.",
    "Rule A on dev-v2: all five conditions hold; paired T2 interval [+0.0103, +0.0347], clean share [+0.0268, "
    "+0.1577]; 21 boards won, 13 lost, 22 tied. The 13 losses are 2 on T2 (both inside the board's threshold, no "
    "regressed board under condition 4), 9 on runtime, 1 on T3 and 1 on vias. dev-v1: 'inconclusive' is the most a "
    "guard suite can say; 3 boards win on T2 (pi-interface 0.60 to 1.00 in both runs), none loses on T2, 26 of its "
    "27 losses are runtime; synthetic mean +0.0005. No T0 or T1 failure in any row of either suite.",
    "No evaluator error row: v21's 168 rows (70 on dev-v2, 98 on dev-v1) needed at most 16 prune rounds, where "
    "v16's rows reach 25 and v20 had 2 error rows and 7 rows at 20 or more. So the 'without the error boards' line "
    "is the verdict itself. v20's two error boards under v21: NRC2016 0.8795 and 0.8193 (bar 0.5944), "
    "4_digit_hex_display 0.9167 in its one run (bar 0.8796).",
    "The re-run: 10 of the 15 re-run boards have the same T2 in both runs. NRC2016 differs and rises in both. Four "
    "first-run changes were not confirmed and count for nothing as a rise or as became clean: "
    "OpenHardwareExG_Shield (clean, then 0.9921 and not clean), deskbot (1.0 clean, then 0.9706), hm-mod-rpi-rtc "
    "(1.0 clean, then 0.9787) and kitspace_RPi_shield (1.0, then 0.9545, the bar's value); each enters the mean "
    "with the mean of its two runs.",
    "Load beside the first run: 19 of the 56 dev-v2 boards were routed while about 28 other tasks were runnable. "
    "The job's cpu_s / wall_s is 1.36 against 1.37 to 1.39 for the bar's runs, so these numbers do not make the "
    "job the source. The second rows show no effect in one direction: 13 of the 19 boards have the same T2 and "
    "clean status in both rows and the mean T2 is 0.9624 in the first rows and 0.9622 in the second. Three of the "
    "12 window-run boards scored higher in the calm second row (karabas-nano 0.8760 to 0.8956 and "
    "kitspace_120-channel 0.4980 to 0.5181, both with runtimes near 260 s; ThinkerShield 0.9733 to 0.9867), and "
    "three of the 7 re-run window boards were clean in the window and not clean in the calm re-run. With one row "
    "per condition, load and run-to-run variation cannot be told apart. Line (4) gives the same answers (line_gain "
    "yes, +0.0217; rule A promote, T2 interval from +0.0108): the load window does not change the verdict.",
    "Load beside the re-run job: 0.056 s per minute of CPU pressure, the calm rate, under the limit of 0.18 (not "
    "calibrated). The Referee's reading after the builder's step (0.79 s per minute) is held against no limit; "
    "this step read stored rows and routed nothing.",
    "Lower tiers and time: v21 is slower than v16. The first dev-v2 run took 4990 s of wall time against 4333 to "
    "4410 s (the 19 window boards' runtime_s sums to 1388 s in the first rows and 1378 s in the second, so the "
    "window did not lengthen their routing); the 14 re-run dev-v2 boards took 958 s and 966 s against 785 s for v16's mean; 9 dev-v2 and "
    "26 dev-v1 boards tie on the higher tiers and lose on runtime. Runtime does not gate here. No new track under "
    "0.1 mm.",
    "Not decided here: whether v21 becomes the line's best and how its steps are counted is the lead's ledger "
    "(comms/plans/methods.md); the freeze of the inner router is the lead's, after its REVIEW and the hidden "
    "test's answer; how an evaluator error row should count is the human's decision (RFC pcb-g5x).",
]

CFGS = {
    "v20": {
        "task": "pcb-wfb", "line": "fr-keepout", "candidate": "fr-keepout@v20", "short": "v20", "router_commit": "f1ef758",
        "champion": "fr-keepout@v16", "vs": "fr-keepout@v16 (e5 bar: per board the mean of 3 A/A runs)",
        "first_id": "fr-keepout@v20-e5", "rr_id": "fr-keepout@v20-e5-rr", "final_id": "fr-keepout@v20-e5-final",
        "bar_id": "fr-keepout@v16-e5-bar",
        "first_job": "e5-aa-j2-20261009-200350", "first_record": "runs/referee/e5-aa/job2-record.json",
        "rr_job": "e5-v20-rr-20261010-010831", "rr_record": "runs/referee/e5-aa/job4-record.json",
        "changed": "runs/referee/e5-aa/v20-changed.json",
        "draft": "scoreboard/reports/2026-10-10-fr-keepout-v20-e5-draft.md",
        "report": "scoreboard/reports/2026-10-10-fr-keepout-v20-e5",
        "boards_out": "runs/referee/e5-aa/v20-verdict-boards.json",
        "suites": SUITES, "error_board": "pcbench__NRC2016_usb_sio",
        "evaluated_line": "fr-keepout@v20 f1ef758",
        "cycle": "20261010-012331-c1", "today": "2026-10-10",
        "load_notes": ["The first dev-v2 run overlapped foreground routing of pcb-n03 on the other CPU group (wall 5229 s "
                       "against 4333 to 4410 s for the champion's three runs). Whether the longer wall time is v20's own "
                       "work or the load is not shown by these numbers."],
        "reading": READING_V20,
    },
    "v21": {
        "task": "pcb-pfo", "line": "fr-keepout", "candidate": "fr-keepout@v21", "short": "v21", "router_commit": "f5d8428",
        "champion": "fr-keepout@v16", "vs": "fr-keepout@v16 (e5 bar: per board the mean of 3 A/A runs)",
        "first_id": "fr-keepout@v21-e5", "rr_id": "fr-keepout@v21-e5-rr", "final_id": "fr-keepout@v21-e5-final",
        "win_id": "fr-keepout@v21-e5-win", "bar_id": "fr-keepout@v16-e5-bar",
        "first_job": "e5-v21-20261010-024836", "first_record": "runs/referee/e5-aa/job5-record.json",
        "rr_job": "e5-v21-rr-20261010-044913", "rr_record": "runs/referee/e5-aa/job6-record.json",
        "changed": "runs/referee/e5-aa/v21-changed.json", "window": "runs/referee/e5-aa/v21-window.json",
        "draft": "scoreboard/reports/2026-10-10-fr-keepout-v21-e5-draft.md",
        "report": "scoreboard/reports/2026-10-10-fr-keepout-v21-e5",
        "boards_out": "runs/referee/e5-aa/v21-verdict-boards.json",
        "suites": SUITES, "error_board": None,
        "evaluated_line": "fr-keepout@v21 f5d8428",
        "cycle": "20261010-052548-c1", "today": "2026-10-10",
        "v20_table": {"changed": "runs/referee/e5-aa/v20-changed.json", "final_id": "fr-keepout@v20-e5-final"},
        "load_notes": [],
        # facts fixed in the bead (LOAD WINDOW paragraph, PLAN c20261010-034313), before any v21 row existed
        "load_first": [
            "uptime load averages (1, 5, 15 min) beside job e5-v21-20261010-024836: 0.42 at launch (02:48:40); 4.67 at "
            "03:03:53; 2.03 at 03:08:20; 28.97, 30.06, 16.86 at 03:27:46; 1.54, 13.14, 15.70 at 03:36:21; 1.77, 4.64, "
            "10.66 at 03:43:19; 2.49, 2.27, 5.89 at 03:55:28; 1.11, 1.55, 3.08 at 04:11:47. About 28 runnable tasks ran "
            "beside the job from about 03:16 to 03:32.",
            "Cause not found. Known beside the job: the builder's placer and KiCad DRC batches (no routing) on CPUs "
            "8-15,24-31, files written 03:02:09 to 03:02:48 and 03:24:18 to 03:26:12. The job itself is not ruled out "
            "as the source by these readings (see item 2). No pressure reading exists from the window.",
        ],
        "pressure": {"launch": ["04:49:15", 13292784186], "lead": ["05:25:55", 13294828163],
                     "referee": ["06:00:26", 13322205596], "calm": 0.06, "limit": 0.18,
                     "uptime_launch": "0.76, 1.73, 2.15", "uptime_lead": "0.95, 1.47, 1.62",
                     "uptime_referee": "0.74, 3.59, 4.06"},
        "reading": READING_V21,
    },
}
CFG = dict(CFGS["v21"])
T2_FLOOR, SPREAD_FACTOR, RISE_BIG, EPS = BP.T2_FLOOR, BP.SPREAD_FACTOR, 0.10, BP.EPS
BODY_START = "The two rule texts below"


def verdict_mark():
    return f"## Verdict ({CFG['task']} step 3"


def mean(xs):
    return sum(xs) / len(xs)


def one_per_board(rows, what, problems):
    out = {}
    for r in rows:
        if r["board"] in out:
            problems.append(f"{what}: board {r['board']} twice")
        out[r["board"]] = r
    return out


def run_val(row, compare):
    t = row["tiers"]
    v = compare.board_value([t])
    d = t.get("detail") or {}
    ci = row.get("candidate_info") or {}
    return {"T2": v["T2"] or 0.0, "T2_measured": v["T2"] is not None, "clean": v["clean"] == 1.0, "T0": v["T0"],
            "T1": v["T1"], "T3": v["T3"], "flags": v["flags"], "status": row.get("status"),
            "runtime_s": row.get("runtime_s"), "error": d.get("error") or t.get("error"),
            "required": d.get("required"), "unconnected_legal": d.get("unconnected_legal"),
            "deleted_copper": d.get("deleted_copper"), "prune_rounds": d.get("prune_rounds"),
            "fr_unrouted": (ci.get("fr_final") or {}).get("unrouted") if isinstance(ci, dict) else None,
            "routed_sha256": (row.get("routed_sha256") or "")[:12]}


def board_entries(bar, first_by, rr_by, compare, rows_by=None, allow_single=()):
    """rows_by: board -> the rows to use instead of first run (+ re-run); allow_single: boards whose one row may
    show the rule-3 rise (the load-window arithmetic only)."""
    n, out = bar["n_runs"], []
    for b in bar["boards"]:
        name = b["board"]
        rows = (rows_by or {}).get(name) or ([first_by[name]] + ([rr_by[name]] if name in rr_by else []))
        runs = [run_val(r, compare) for r in rows]
        thr = max(T2_FLOOR, SPREAD_FACTOR * b["T2_spread"])
        d = [r["T2"] - b["T2"] for r in runs]
        bar_short = any(b.get("T1_by_run") or [b.get("T1_shorts")])
        f = runs[0]
        first = {"a_up": d[0] > thr + EPS, "a_down": d[0] < -thr - EPS,
                 "b_clean": b["clean_runs"] == 0 and f["clean"], "b_unclean": b["clean_runs"] == n and not f["clean"],
                 "c": (not f["T0"]) or (f["T1"] or 0) > 0}
        e = {"board": name, "group": b["group"], "bar_T2": b["T2"], "spread": b["T2_spread"], "threshold": thr,
             "bar_clean_runs": b["clean_runs"], "bar_T0_ok": b["T0_ok"], "bar_short": bar_short, "runs": runs,
             "n_runs": len(runs), "use_T2": mean([r["T2"] for r in runs]), "first_run": first,
             "changed_first_run": any(first.values()),
             "rise": all(x > thr + EPS for x in d), "fall": all(x < -thr - EPS for x in d),
             "rise_010": (len(runs) >= 2 or name in allow_single) and all(x >= RISE_BIG - EPS for x in d),
             "became_clean": b["clean_runs"] == 0 and all(r["clean"] for r in runs),
             "became_unclean": b["clean_runs"] == n and not any(r["clean"] for r in runs),
             "mixed_clean": b["clean_runs"] == n and len({r["clean"] for r in runs}) == 2,
             "new_T0": bool(b["T0_ok"]) and not all(r["T0"] for r in runs),
             "new_T1": (not bar_short) and any((r["T1"] or 0) > 0 for r in runs),
             "input_sha256": b.get("input_sha256")}
        e["delta"] = e["use_T2"] - e["bar_T2"]
        e["counted"] = [k for k in ("rise", "fall", "rise_010", "became_clean", "became_unclean", "new_T0", "new_T1")
                        if e[k]]
        out.append(e)
    return out


def gain(entries, floor):
    bar_mean, use_mean = mean([e["bar_T2"] for e in entries]), mean([e["use_T2"] for e in entries])
    first_mean = mean([e["runs"][0]["T2"] for e in entries])
    need = max(floor, min(0.01, (1 - bar_mean) / 4))
    names = {k: [e["board"] for e in entries if e[k]] for k in ("became_clean", "became_unclean", "rise_010", "rise", "fall")}
    rules = {"1_mean_T2": use_mean - bar_mean >= need - EPS,
             "2_became_clean": len(names["became_clean"]) >= 2 and not names["became_unclean"],
             "3_rise_010": bool(names["rise_010"]) and not names["fall"]}
    return {"n": len(entries), "bar_mean_T2": bar_mean, "use_mean_T2": use_mean, "first_run_mean_T2": first_mean,
            "diff": use_mean - bar_mean, "needed": need, "noise_floor": floor, "rules": rules, **names}


def never_items(by_suite, syn, syn_floor):
    t0 = [f"{sv}:{e['board']}" for sv, es in by_suite.items() for e in es if e["new_T0"]]
    t1 = [f"{sv}:{e['board']}" for sv, es in by_suite.items() for e in es if e["new_T1"]]
    out = {"new_T0_failures": t0, "new_T1_failures": t1, "synthetic": None, "synthetic_fall": False}
    if syn:
        bm, um = mean([e["bar_T2"] for e in syn]), mean([e["use_T2"] for e in syn])
        out["synthetic"] = {"n": len(syn), "bar_mean_T2": bm, "use_mean_T2": um, "diff": um - bm, "noise_floor": syn_floor}
        out["synthetic_fall"] = um - bm < -syn_floor - EPS
    return out


def line_gain(g, nv):
    met = [k for k, v in g["rules"].items() if v]
    why = []
    if nv["new_T0_failures"]:
        why.append("new T0 failure on " + ", ".join(nv["new_T0_failures"]))
    if nv["new_T1_failures"]:
        why.append("new T1 failure on " + ", ".join(nv["new_T1_failures"]))
    if nv["synthetic_fall"]:
        why.append(f"synthetic mean T2 fell by {-nv['synthetic']['diff']:.4f}, more than the floor")
    if why:
        tail = f" (Gain rules met otherwise: {', '.join(met)})" if met else " (no Gain rule met either)"
        return {"verdict": "no", "rule": "never a gain: " + "; ".join(why) + tail, "vs": CFG["vs"]}
    if met:
        text = {"1_mean_T2": f"rule 1: real mean T2 {g['diff']:+.4f}, needed {g['needed']:+.4f}",
                "2_became_clean": f"rule 2: {len(g['became_clean'])} real boards became clean in both runs, 0 became unclean",
                "3_rise_010": f"rule 3: {len(g['rise_010'])} real boards up by 0.10 or more in both runs, 0 falls"}
        return {"verdict": "yes", "rule": "; ".join(text[k] for k in met), "vs": CFG["vs"]}
    return {"verdict": "no", "rule": "none of the three Gain rules is met", "vs": CFG["vs"]}


def rule_a(doc_a, doc_b, compare, drop=()):
    ra = [r for r in doc_a["rows"] if r["board"] not in drop]
    rb = [r for r in doc_b["rows"] if r["board"] not in drop]
    dec = compare.decide(ra, rb, doc_a["meta"], doc_b["meta"], doc_a["meta"].get("suite_role", doc_a["meta"]["suite"]))
    per_board = dec.pop("per_board")
    dec.pop("params", None)
    return dec, per_board


def overall(decs):
    dv = next(s["sv"] for s in CFG["suites"] if s["decides"])
    d = decs[dv]["decision"]
    rejecting = [sv for sv, x in decs.items() if sv != dv and x["decision"] == "reject"]
    if d == "promote" and not rejecting:
        return "promote, pending hidden test"
    if d == "promote":
        return f"no promote: guard suite {', '.join(rejecting)} rejects"
    return d


def clean_counts(entries, bar):
    n = bar["n_runs"]
    return {"boards": len(entries),
            "champion_clean_by_run": [sum(bool(b["clean_by_run"][i]) for b in bar["boards"]
                                          if b["board"] in {e["board"] for e in entries}) for i in range(n)],
            "champion_clean_in_all_runs": sum(e["bar_clean_runs"] == n for e in entries),
            "champion_clean_in_no_run": sum(e["bar_clean_runs"] == 0 for e in entries),
            "candidate_clean_first_run": sum(e["runs"][0]["clean"] for e in entries),
            "candidate_clean_in_every_run": sum(all(r["clean"] for r in e["runs"]) for e in entries)}


def rnd(o, nd=6):
    if isinstance(o, float):
        return round(o, nd)
    if isinstance(o, dict):
        return {k: rnd(v, nd) for k, v in o.items()}
    if isinstance(o, list):
        return [rnd(v, nd) for v in o]
    return o


def f4(x, sign=False):
    return "-" if x is None else (f"{x:+.4f}" if sign else f"{x:.4f}")


def yn(x):
    return "yes" if x else "no"


def dec_line(sv, d):
    b2, bc = d["bootstrap"]["T2"], d["bootstrap"]["clean_pass"]
    conds = ", ".join(f"{k} {'yes' if v else 'NO'}" for k, v in d["conditions"].items())
    return (f"- {sv} (role {d['suite_role']}): **{d['decision']}** ({d['reason']}). Conditions: {conds}. Boards "
            f"won / lost / tied: {d['wins']} / {d['losses']} / {d['ties']}; by tier {json.dumps(d['per_tier'])}. Paired "
            f"bootstrap 95%: T2 [{f4(b2.get('lo'), True)}, {f4(b2.get('hi'), True)}], clean share "
            f"[{f4(bc.get('lo'), True)}, {f4(bc.get('hi'), True)}]. Regressed boards (condition 4): "
            f"{', '.join(d['regressed_boards']) or 'none'}.")


def gain_lines(label, g):
    r, c = g["rules"], CFG["short"]
    return [f"- {label} ({g['n']} real boards): v16 bar mean T2 {f4(g['bar_mean_T2'])}, {c} {f4(g['use_mean_T2'])} "
            f"(first run alone {f4(g['first_run_mean_T2'])}), difference {f4(g['diff'], True)}; needed "
            f"{f4(g['needed'], True)} (noise floor {g['noise_floor']}).",
            f"  - rule 1 (mean T2): **{yn(r['1_mean_T2'])}**.",
            f"  - rule 2 (2 or more became clean, none unclean, both runs): **{yn(r['2_became_clean'])}**; became "
            f"clean {len(g['became_clean'])} ({', '.join(g['became_clean']) or 'none'}), became unclean "
            f"{len(g['became_unclean'])} ({', '.join(g['became_unclean']) or 'none'}).",
            f"  - rule 3 (a board up by 0.10 or more in both runs, no fall): **{yn(r['3_rise_010'])}**; up by 0.10 or "
            f"more {len(g['rise_010'])} ({', '.join(g['rise_010']) or 'none'}); falls beyond the threshold in both "
            f"runs {len(g['fall'])} ({', '.join(g['fall']) or 'none'}).",
            f"  - wins and losses by board (beyond max(.03, 3 x spread) in every run): {len(g['rise'])} up, "
            f"{len(g['fall'])} down."]


def minutes(t0, t1):
    a, b = ([int(x) for x in t.split(":")] for t in (t0, t1))
    return ((b[0] - a[0]) * 3600 + (b[1] - a[1]) * 60 + (b[2] - a[2])) / 60


def window_rows(sv, folder, release, rr_rec, first, first_by, rr_by, changed_boards, problems):
    """The window run's rows, checked like the re-run's. Returns None after a problem."""
    win = BP.load(MAIN / CFG["window"])
    wb = list(win["window_boards"])
    p = MAIN / "runs/eval" / CFG["win_id"] / folder / "summary.json"
    doc = BP.load(p)
    win_by = one_per_board(doc["rows"], f"{sv} window run", problems)
    want = sorted(b for b in wb if b not in changed_boards)
    rec = [r for r in rr_rec["runs"] if r["suite"] == folder and r["id"] == CFG["win_id"]]
    if len(rec) != 1:
        problems.append(f"{sv}: {len(rec)} window-run records")
        return None
    rec = rec[0]
    if rec["status"] != "done" or rec["rc"] != 0 or rec["censored"] or rec["rows"] != len(rec["boards"]):
        problems.append(f"{sv}: window-run record status {rec['status']}, rc {rec['rc']}, censored {rec['censored']}")
    m, m0 = doc["meta"], first["meta"]
    g = m.get("canary_gate") or {}
    if m.get("eval_commit") != release:
        problems.append(f"{sv}: window run eval_commit is not the release commit")
    if g.get("flagged") != g.get("total") or g.get("false_positives"):
        problems.append(f"{sv}: window-run canary gate not passed: {g}")
    diff = [k for k in BP.SAME if m.get(k) != m0.get(k)] + [k for k in ("seeds",) if m.get(k) != m0.get(k)]
    if diff:
        problems.append(f"{sv}: window-run meta differs from the first run in {diff}")
    if sorted(win_by) != want or sorted(rec["boards"]) != want or sorted(m.get("subset") or []) != want:
        problems.append(f"{sv}: the window run did not return exactly the window boards that were not re-run "
                        f"(want {len(want)}, rows {len(win_by)}, record {len(rec['boards'])})")
    if not win.get("closed") or any(b not in first_by for b in wb):
        problems.append(f"{sv}: window list not closed or names a board outside the first run")
    for b, r in win_by.items():
        if r.get("status") != "ok" or r.get("seed") != first_by.get(b, {}).get("seed"):
            problems.append(f"{sv}: window row {b} status {r.get('status')} seed {r.get('seed')}")
        if r.get("input_sha256") != first_by.get(b, {}).get("input_sha256"):
            problems.append(f"{sv}: window-run input of {b} differs from the first run's")
    second = {b: rr_by[b] if b in rr_by else win_by.get(b) for b in wb}
    return {"file": win, "boards": wb, "second": second, "rec": rec, "path": p,
            "source": {b: CFG["rr_id"] if b in rr_by else CFG["win_id"] for b in wb}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--eval-root", required=True)
    ap.add_argument("--cfg", choices=sorted(CFGS))
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--expect", help="stored stdout summary: write nothing, print only whether this run equals it")
    ap.add_argument("--out-summary", help="also write the printed summary to this file")
    a = ap.parse_args(argv)
    if a.cfg:
        CFG.clear()
        CFG.update(CFGS[a.cfg])
    c = CFG["short"]
    mark = verdict_mark()
    champs = BP.load(MAIN / "scoreboard/champions.json")
    release = champs["release_commit"]
    _root, compare, _ = BP.release_eval(a.eval_root, release)
    import compare_reports as CR  # after release_eval: its `from eval import compare` then finds the release module
    if CR.compare is not compare:
        BP.stop("compare_reports imported another eval.compare than the release one")
    problems: list[str] = []
    draft, report_md = MAIN / CFG["draft"], MAIN / (CFG["report"] + ".md")
    src = draft if draft.exists() else report_md
    BP.need_draft(BP.rel(src))
    src_text = src.read_text()
    if BODY_START not in src_text:
        BP.stop(f"{BP.rel(src)} has no line starting '{BODY_START}'")
    body = src_text[src_text.index(BODY_START):]
    if mark in body:
        body = body[:body.index(mark)]
    body = body.rstrip() + "\n"

    rr_rec, first_rec = BP.load(MAIN / CFG["rr_record"]), BP.load(MAIN / CFG["first_record"])
    if not str(rr_rec.get("release_commit", "")).startswith(release[:7]) or not release.startswith(str(rr_rec.get("release_commit"))[:7]):
        problems.append("re-run record names another release commit")
    changed_file = BP.load(MAIN / CFG["changed"])
    changed_text = json.dumps(changed_file)
    cand_sha = {x["suite"]: x["sha256"] for x in changed_file["candidate_runs"]}
    S, by_suite, docs, width, timing = {}, {}, {}, {}, {}
    for s in CFG["suites"]:
        sv, folder = s["sv"], s["folder"]
        cs = champs["suites"][sv]
        bar_path = MAIN / cs["champion_results"]
        bar = BP.load(bar_path)
        noise = BP.load(MAIN / cs["noise"])
        if BP.sha(bar_path) != cs["champion_results_sha256"]:
            problems.append(f"{sv}: bar file sha256 differs from champions.json")
        first_p = MAIN / "runs/eval" / CFG["first_id"] / folder / "summary.json"
        rr_p = MAIN / "runs/eval" / CFG["rr_id"] / folder / "summary.json"
        bar_p = MAIN / "runs/eval" / CFG["bar_id"] / folder / "summary.json"
        first, rr, bar_doc = BP.load(first_p), BP.load(rr_p), BP.load(bar_p)
        if BP.sha(first_p) != cand_sha.get(sv):
            problems.append(f"{sv}: first-run summary changed since the changed list was written")
        if [m["sha256"] for m in bar_doc["meta"].get("merged_from", [])] != cs["champion_runs_sha256"]:
            problems.append(f"{sv}: merged champion rows are not champions.json's champion_runs")
        bad = BP.bar_mismatches(bar_doc["rows"], bar, compare)
        if bad:
            problems.append(f"{sv}: merged champion rows differ from the bar file on {bad[:3]}")
        first_by = one_per_board(first["rows"], f"{sv} first run", problems)
        rr_by = one_per_board(rr["rows"], f"{sv} re-run", problems)
        rec = [r for r in rr_rec["runs"] if r["suite"] == folder and r["id"] == CFG["rr_id"]]
        if len(rec) != 1:
            problems.append(f"{sv}: {len(rec)} re-run records")
            continue
        rec = rec[0]
        if rec["status"] != "done" or rec["rc"] != 0 or rec["censored"] or rec["rows"] != len(rec["boards"]):
            problems.append(f"{sv}: re-run record status {rec['status']}, rc {rec['rc']}, censored {rec['censored']}")
        m, m0 = rr["meta"], first["meta"]
        g = m.get("canary_gate") or {}
        if m.get("eval_commit") != release or m0.get("eval_commit") != release:
            problems.append(f"{sv}: eval_commit is not the release commit")
        if g.get("flagged") != g.get("total") or g.get("false_positives"):
            problems.append(f"{sv}: re-run canary gate not passed: {g}")
        diff = [k for k in BP.SAME if m.get(k) != m0.get(k)] + [k for k in ("seeds",) if m.get(k) != m0.get(k)]
        if diff:
            problems.append(f"{sv}: re-run meta differs from the first run in {diff}")
        entries = board_entries(bar, first_by, {}, compare)       # first run only: which boards changed
        want = sorted(e["board"] for e in entries if e["changed_first_run"])
        if sorted(rr_by) != want or sorted(rec["boards"]) != want or sorted(m.get("subset") or []) != want:
            problems.append(f"{sv}: the re-run did not return exactly the changed boards "
                            f"(want {len(want)}, rows {len(rr_by)}, record {len(rec['boards'])})")
        if any(b not in changed_text for b in want):
            problems.append(f"{sv}: a changed board is not in {CFG['changed']}")
        for b, r in rr_by.items():
            if r.get("status") != "ok" or r.get("seed") != first_by.get(b, {}).get("seed"):
                problems.append(f"{sv}: re-run row {b} status {r.get('status')} seed {r.get('seed')}")
            if r.get("input_sha256") != first_by.get(b, {}).get("input_sha256"):
                problems.append(f"{sv}: re-run input of {b} differs from the first run's")
        entries = board_entries(bar, first_by, rr_by, compare)
        for e in entries:
            if e["n_runs"] == 1 and e["counted"]:
                problems.append(f"{sv}: unchanged board {e['board']} shows {e['counted']}")
        doc, _count = BP.merge_runs([first_p, rr_p])
        doc["aggregate"] = compare.aggregate(doc["rows"])
        docs[sv] = (doc, bar_doc)
        by_suite[sv] = entries
        frec = [r for r in first_rec["runs"] if r["suite"] == folder and r["id"] == CFG["first_id"]]
        keys = ("started", "finished", "wall_s", "cpu_s", "load_start", "load_end")
        rb = sorted(rr_by)
        timing[sv] = {"first_run": {k: frec[0].get(k) for k in keys} if frec else None,
                      "re_run": {k: rec.get(k) for k in keys},
                      "re_run_boards_runtime_s": {"first_run": round(sum(first_by[b]["runtime_s"] for b in rb), 1),
                                                  "re_run": round(sum(rr_by[b]["runtime_s"] for b in rb), 1),
                                                  "champion_mean": round(sum(mean(x["runtime_s_by_run"]) for x in bar["boards"] if x["board"] in rr_by), 1)},
                      "champion_runs_wall_s": [r.get("wall_s") for r in bar.get("runs", []) if isinstance(r, dict)]}
        inputs = MAIN / "runs/suites" / folder
        for tag, rid in (("first_run", CFG["first_id"]), ("re_run", CFG["rr_id"])):
            w = CR.width_scan(MAIN / "runs/eval" / rid / folder, inputs)
            width[f"{sv} {tag}"] = {"boards_scanned": w["boards_scanned"],
                                    "inputs_found": sum(v["input"] is not None for v in w["boards"].values()),
                                    "new_tracks": sum(v["new_tracks"] or 0 for v in w["boards"].values()),
                                    "flagged_below_0.1mm": w["flagged"],
                                    "new_zero_width": sum(v["new_zero"] or 0 for v in w["boards"].values())}
        S[sv] = {"bar": bar, "noise": noise, "first_p": first_p, "rr_p": rr_p, "bar_p": bar_p, "rec": rec,
                 "first_by": first_by, "rr_by": rr_by, "win": None}
        if s["decides"] and CFG.get("window"):
            S[sv]["win"] = window_rows(sv, folder, release, rr_rec, first, first_by, rr_by, set(want), problems)
    if problems:
        print(json.dumps({"problems": problems}, indent=1))
        return 1

    # ---- the verdict, computed once from the Use values
    dv = next(s["sv"] for s in CFG["suites"] if s["decides"])
    floors = {sv: {g: x["noise_floor"] for g, x in S[sv]["noise"]["groups"].items()} for sv in S}
    real = {sv: [e for e in es if e["group"] == "real"] for sv, es in by_suite.items()}
    syn = [e for sv, es in by_suite.items() for e in es if e["group"] == "synthetic"]
    syn_floor = next((f["synthetic"] for f in floors.values() if "synthetic" in f), None)
    gains = {sv: gain(real[sv], floors[sv]["real"]) for sv in real}
    nv = never_items(by_suite, syn, syn_floor)
    lg = line_gain(gains[dv], nv)
    decs, per_board = {}, {}
    for sv, (doc, bar_doc) in docs.items():
        decs[sv], per_board[sv] = rule_a(doc, bar_doc, compare)
    rule_a_overall = overall(decs)
    eb = CFG.get("error_board")

    def without_boards(drop, label):
        wb = {sv: [e for e in es if e["board"] not in drop] for sv, es in by_suite.items()}
        wg = gain([e for e in wb[dv] if e["group"] == "real"], floors[dv]["real"])
        wl = line_gain(wg, never_items(wb, [e for e in syn if e["board"] not in drop], syn_floor))
        wd = {sv: rule_a(doc, bar_doc, compare, drop=drop)[0] for sv, (doc, bar_doc) in docs.items()}
        return {"boards": sorted(drop), "label": label, "line_gain": wl,
                "gain": {k: wg[k] for k in ("n", "bar_mean_T2", "use_mean_T2", "diff", "needed", "rules")},
                "rule_A": {sv: {"decision": d["decision"], "reason": d["reason"], "conditions": d["conditions"],
                                "wins": d["wins"], "losses": d["losses"], "ties": d["ties"],
                                "bootstrap_T2": d["bootstrap"]["T2"]} for sv, d in wd.items()},
                "rule_A_overall": overall(wd)}

    err_boards = {e["board"] for es in by_suite.values() for e in es if any(r["error"] for r in e["runs"])}
    without = []
    if eb:
        without.append(without_boards({eb}, "arithmetic only, not a verdict (the variant the lead asked for before the re-run)"))
        if err_boards != {eb}:
            without.append(without_boards(err_boards, "arithmetic only, not a verdict (every board with an error row in "
                                                      "either run; added after the numbers were seen)"))
    elif err_boards:
        without.append(without_boards(err_boards, "arithmetic only, not a verdict (every board that has an evaluator error "
                                                  "row in either run; derived from the rows, none named before them)"))
    prune = {}
    for sv, es in by_suite.items():
        ch = [t for ts in compare.group_rows(docs[sv][1]["rows"]).values() for t in ts]
        ch_n = [(t.get("detail") or {}).get("prune_rounds") for t in ch]
        ch_n = [x for x in ch_n if x is not None]
        cand = [(e["board"], i + 1, r) for e in es for i, r in enumerate(e["runs"])]
        cn = [r["prune_rounds"] for _, _, r in cand if r["prune_rounds"] is not None]
        prune[sv] = {"champion_rows": len(ch), "champion_error_rows": sum("error" in t.get("flags", []) for t in ch),
                     "champion_max_prune_rounds": max(ch_n) if ch_n else None,
                     "champion_rows_20_or_more": sum(x >= 20 for x in ch_n),
                     "candidate_rows": len(cand), "candidate_max_prune_rounds": max(cn) if cn else None,
                     "candidate_error_rows": [f"{b} (run {i})" for b, i, r in cand if r["error"]],
                     "candidate_rows_20_or_more": [f"{b} (run {i}): {r['prune_rounds']}" for b, i, r in cand
                                                   if (r["prune_rounds"] or 0) >= 20]}
    changed = {sv: [e for e in es if e["n_runs"] == 2] for sv, es in by_suite.items()}
    mixed = [f"{sv}:{e['board']}" for sv, es in by_suite.items() for e in es if e["mixed_clean"]]
    falls = {}
    for sv, es in by_suite.items():
        bar_rows = compare.group_rows(docs[sv][1]["rows"])
        for e in es:
            if any(r["T2"] - e["bar_T2"] < -e["threshold"] - EPS for r in e["runs"]):
                ch = [{"T2": t.get("T2_legal_completion"), **{k: (t.get("detail") or {}).get(k) for k in
                       ("required", "unconnected_legal", "deleted_copper", "prune_rounds")}} for t in bar_rows[e["board"]]]
                falls[f"{sv}:{e['board']}"] = {"fall_in_every_run": e["fall"], "bar_T2": e["bar_T2"], "champion_runs": ch,
                                              "candidate_runs": [{k: r[k] for k in ("T2", "T2_measured", "required",
                                                                  "unconnected_legal", "deleted_copper", "prune_rounds",
                                                                  "fr_unrouted", "error")} for r in e["runs"]]}
    cc = {sv: {g: clean_counts([e for e in es if e["group"] == g], S[sv]["bar"]) for g in sorted({e["group"] for e in es})}
          for sv, es in by_suite.items()}

    # ---- load window (information and line (4); never part of the verdict above)
    load, W = None, S[dv].get("win")
    if W:
        sec, fb = W["second"], S[dv]["first_by"]
        alt = board_entries(S[dv]["bar"], fb, S[dv]["rr_by"], compare, rows_by={b: [sec[b]] for b in W["boards"]},
                            allow_single=set(sec))
        alt_suite = {**by_suite, dv: alt}
        ag = gain([e for e in alt if e["group"] == "real"], floors[dv]["real"])
        alg = line_gain(ag, never_items(alt_suite, [e for es in alt_suite.values() for e in es if e["group"] == "synthetic"],
                                        syn_floor))
        doc, bar_doc = docs[dv]
        seen, rows = set(), []
        for r in doc["rows"]:
            if r["board"] not in sec:
                rows.append(r)
            elif r["board"] not in seen:
                seen.add(r["board"])
                rows.append(sec[r["board"]])
        ad = rule_a({"meta": doc["meta"], "rows": rows}, bar_doc, compare)[0]
        a_overall = overall({**decs, dv: ad})
        ev = {e["board"]: e for e in by_suite[dv]}
        table = []
        for b in W["boards"]:
            e, r1, r2 = ev[b], run_val(fb[b], compare), run_val(sec[b], compare)
            table.append({"board": b, "bar_T2": e["bar_T2"], "spread": e["spread"], "threshold": e["threshold"],
                          "bar_clean_runs": e["bar_clean_runs"], "re_run": b in S[dv]["rr_by"], "verdict_T2": e["use_T2"],
                          "first": {k: r1[k] for k in ("T2", "clean", "runtime_s", "T0", "error")},
                          "second": {"run_id": W["source"][b], **{k: r2[k] for k in ("T2", "clean", "runtime_s", "T0", "error")}}})
        out_w = [e for e in by_suite[dv] if e["board"] not in sec]
        frec = timing[dv]["first_run"] or {}
        bar_runs = [r for r in S[dv]["bar"].get("runs", []) if isinstance(r, dict)]
        ratio = (frec["cpu_s"] / frec["wall_s"]) if frec.get("cpu_s") and frec.get("wall_s") else None
        differs = alg["verdict"] != lg["verdict"] or a_overall != rule_a_overall
        load = {"window": W["file"]["window"], "window_file": CFG["window"], "window_boards": len(W["boards"]),
                "window_boards_re_run": sum(t["re_run"] for t in table),
                "window_run": {"run_id": CFG["win_id"], "job": CFG["rr_job"], "boards": len(W["rec"]["boards"]),
                               **{k: W["rec"].get(k) for k in ("started", "finished", "wall_s", "cpu_s", "load_start", "load_end")}},
                "readings": CFG["load_first"],
                "job_record": {r["suite"]: {k: r.get(k) for k in ("started", "finished", "load_start", "load_end", "wall_s", "cpu_s")}
                               for r in first_rec["runs"] if r["id"] == CFG["first_id"]},
                "cpu_per_wall": {"candidate_wall_s": frec.get("wall_s"), "candidate_cpu_s": frec.get("cpu_s"), "candidate": ratio,
                                 "champion_wall_s": [r.get("wall_s") for r in bar_runs],
                                 "champion": [r["cpu_s"] / r["wall_s"] for r in bar_runs if r.get("cpu_s") and r.get("wall_s")],
                                 "candidate_above_2": bool(ratio and ratio > 2)},
                "means_T2": {"window_bar": mean([t["bar_T2"] for t in table]), "window_first_rows": mean([t["first"]["T2"] for t in table]),
                             "window_second_rows": mean([t["second"]["T2"] for t in table]),
                             "outside_bar": mean([e["bar_T2"] for e in out_w]), "outside_first_rows": mean([e["runs"][0]["T2"] for e in out_w])},
                "runtime_s": {"window_first_rows": round(sum(t["first"]["runtime_s"] for t in table), 1),
                              "window_second_rows": round(sum(t["second"]["runtime_s"] for t in table), 1),
                              "window_champion_mean": round(sum(mean(x["runtime_s_by_run"]) for x in S[dv]["bar"]["boards"] if x["board"] in sec), 1)},
                "clean": {"window_first_rows": sum(t["first"]["clean"] for t in table), "window_second_rows": sum(t["second"]["clean"] for t in table)},
                "rows_differing": [t["board"] for t in table if abs(t["first"]["T2"] - t["second"]["T2"]) > EPS or t["first"]["clean"] != t["second"]["clean"]],
                "table": table,
                "line_4": {"label": "arithmetic only, not a verdict", "line_gain": alg,
                           "gain": {k: ag[k] for k in ("n", "bar_mean_T2", "use_mean_T2", "diff", "needed", "rules")},
                           "counts": {k: len(ag[k]) for k in ("became_clean", "became_unclean", "rise_010", "rise", "fall")},
                           "rule_A": {"decision": ad["decision"], "reason": ad["reason"], "conditions": ad["conditions"],
                                      "wins": ad["wins"], "losses": ad["losses"], "ties": ad["ties"], "bootstrap_T2": ad["bootstrap"]["T2"]},
                           "rule_A_overall": a_overall},
                "differs_from_verdict": differs,
                "closing": ("load caveat applies: the lead decides before v21's steps are counted" if differs
                            else "the load window does not change the verdict")}
    pres, P = None, CFG.get("pressure")
    if P:
        mins = minutes(P["launch"][0], P["lead"][0])
        rate = (P["lead"][1] - P["launch"][1]) / 1e6 / mins
        mins2 = minutes(P["lead"][0], P["referee"][0])
        pres = {**P, "minutes": mins, "rate_s_per_min": rate, "above_limit": rate > P["limit"],
                "after_builder_minutes": mins2, "after_builder_rate_s_per_min": (P["referee"][1] - P["lead"][1]) / 1e6 / mins2,
                "job_record_load": [r.get("load_start") for r in rr_rec["runs"]] + [rr_rec["runs"][-1].get("load_end")]}
    v20_rows, vt = [], CFG.get("v20_table")
    if vt:
        folder_of = {s["sv"]: s["folder"] for s in CFG["suites"]}
        sv_of = {s["folder"]: s["sv"] for s in CFG["suites"]}
        cache = {}
        for x in BP.load(MAIN / vt["changed"])["changed"]:
            sv = x["suite"] if x["suite"] in folder_of else sv_of[x["suite"]]
            if sv not in cache:
                cache[sv] = compare.group_rows(BP.load(MAIN / "runs/eval" / vt["final_id"] / folder_of[sv] / "summary.json")["rows"])
            t2 = [compare.board_value([t])["T2"] or 0.0 for t in cache[sv].get(x["board"], [])]
            e = next(e for e in by_suite[sv] if e["board"] == x["board"])
            v20_rows.append({"suite": sv, "board": x["board"], "bar_T2": e["bar_T2"], "v20_T2": mean(t2) if t2 else None,
                             "v20_T2_by_run": t2, "v21_T2": e["use_T2"], "v21_T2_by_run": [r["T2"] for r in e["runs"]]})

    promote = rule_a_overall.startswith("promote")
    caveat = bool(load and load["differs_from_verdict"])
    ht_note = ("not run: rule A says promote, but the load caveat applies; the lead decides first (no hidden-test task)"
               if promote and caveat else
               "promote decision pending: run tools/holdout --need not-worse first (not run in this step)"
               if promote else "not run: no promote decision")
    report = rnd({
        "id": CFG["candidate"], "task": CFG["task"], "line": CFG["line"], "router_commit": CFG["router_commit"],
        "status": "e5", "release": "e5", "release_commit": release, "date": CFG["today"], "cycle": CFG["cycle"],
        "generated_by": "scoreboard/tools/verdict_rerun.py",
        "line_gain": lg,
        "rule_A": {"overall": rule_a_overall, "suites": decs},
        "hidden_test": None,
        "hidden_test_note": ht_note,
        "champions_json": "unchanged",
        "pairing": {sv: {"A": f"runs/eval/{CFG['final_id']}/{s['folder']}/summary.json",
                         "A_from": [BP.rel(S[sv]["first_p"]), BP.rel(S[sv]["rr_p"])],
                         "B": BP.rel(S[sv]["bar_p"]), "B_sha256": BP.sha(S[sv]["bar_p"]),
                         "bar_file": champs["suites"][sv]["champion_results"], "noise_file": champs["suites"][sv]["noise"]}
                    for s in CFG["suites"] for sv in [s["sv"]]},
        "re_run": {"job": CFG["rr_job"], "run_id": CFG["rr_id"], "record": CFG["rr_record"],
                   "boards": {sv: sorted(e["board"] for e in es) for sv, es in changed.items()},
                   "subset_note": "board-subset run (meta.subset): never published as a baseline, never paired on its own"},
        "first_run": {"job": CFG["first_job"], "run_id": CFG["first_id"], "record": CFG["first_record"]},
        "gain": {sv: g for sv, g in gains.items()}, "deciding_suite": dv, "never_a_gain": nv,
        "clean_mixed_boards_condition_4_only": mixed,
        "clean_counts": cc, "error_boards": sorted(err_boards), "without_error_boards": without, "prune_rounds": prune,
        "changed_boards": {sv: [{k: e[k] for k in ("board", "group", "bar_T2", "spread", "threshold", "bar_clean_runs",
                                                   "use_T2", "delta", "counted", "first_run", "runs")} for e in es]
                           for sv, es in changed.items()},
        "falls": falls, "width_scan": width, "timing": timing,
        **({"load_beside_first_run": load} if load else {}), **({"load_beside_re_run": pres} if pres else {}),
        **({"v20_table": {"label": "informational, v20's verdict stands", "rows": v20_rows}} if vt else {}),
        "reading": CFG["reading"],
    })
    final_docs = {}
    for s in CFG["suites"]:
        out = MAIN / "runs/eval" / CFG["final_id"] / s["folder"] / "summary.json"
        text = json.dumps(docs[s["sv"]][0], indent=1)
        if out.exists() and out.read_text() != text:
            BP.stop(f"{BP.rel(out)} exists and differs: move it aside first")
        final_docs[out] = text
    if a.check:
        print(json.dumps({"check": "ok", "problems": [], "cfg": c,
                          "suites": {sv: {"boards": len(es), "re_run_boards": len(changed[sv])} for sv, es in by_suite.items()},
                          "window_boards": len(W["boards"]) if W else None,
                          "window_run_boards": len(W["rec"]["boards"]) if W else None,
                          "would_write": [BP.rel(p) for p in final_docs] + [CFG["report"] + ".json", CFG["report"] + ".md"]}))
        return 0
    g = gains[dv]
    summary = rnd({
        "line_gain": lg, "rule_A_overall": rule_a_overall,
        "rule_A": {sv: [d["decision"], d["reason"], d["wins"], d["losses"], d["ties"]] for sv, d in decs.items()},
        dv: {k: g[k] for k in ("bar_mean_T2", "use_mean_T2", "first_run_mean_T2", "diff", "needed", "rules")},
        "counts": {k: len(g[k]) for k in ("became_clean", "became_unclean", "rise_010", "rise", "fall")},
        "never": {k: nv[k] for k in ("new_T0_failures", "new_T1_failures", "synthetic_fall")},
        "synthetic_diff": (nv["synthetic"] or {}).get("diff"), "mixed_clean": mixed,
        "without_error_boards": [{"n_dropped": len(w["boards"]), "line_gain": w["line_gain"]["verdict"],
                                  "rules": w["gain"]["rules"], "diff": w["gain"]["diff"], "needed": w["gain"]["needed"],
                                  "rule_A": w["rule_A_overall"],
                                  "rule_A_suites": {sv: [d["decision"], d["reason"], d["bootstrap_T2"].get("lo")]
                                                    for sv, d in w["rule_A"].items()}} for w in without],
        "prune_rounds": prune,
        "width_flagged": {k: len(w["flagged_below_0.1mm"]) for k, w in width.items()},
        "out": [CFG["report"] + ".json", CFG["report"] + ".md"]}, 5)
    if load:
        l4 = load["line_4"]
        summary["load_window"] = rnd({"line_gain": l4["line_gain"]["verdict"], "rules": l4["gain"]["rules"], "diff": l4["gain"]["diff"],
                                      "rule_A": l4["rule_A_overall"], "rule_A_dev": [l4["rule_A"]["decision"], l4["rule_A"]["reason"]],
                                      "differs": load["differs_from_verdict"], "means_T2": load["means_T2"],
                                      "clean": load["clean"], "rows_differing": len(load["rows_differing"]),
                                      "cpu_per_wall": load["cpu_per_wall"]["candidate"]}, 5)
    if pres:
        summary["re_run_pressure_s_per_min"] = round(pres["rate_s_per_min"], 4)
    if a.expect:
        exp, got = BP.load(MAIN / a.expect), json.loads(json.dumps(summary))
        bad = [k for k in exp if got.get(k) != exp[k]]
        print(json.dumps({"check": "expect", "cfg": c, "file": a.expect, "same": not bad, "differing_keys": bad,
                          "keys_compared": len(exp), "extra_keys": [k for k in got if k not in exp], "written": []}))
        return 0 if not bad else 1

    # ---- markdown
    md = [f"# {CFG['candidate']} (router {CFG['router_commit']}) under e5 against the champion bar {CFG['champion']}, "
          f"dev-v2 and dev-v1 ({CFG['task']})", "",
          f"Status: Referee result, evaluator e5 (release {release[:7]}), {CFG['today']}, cycle {CFG['cycle']}. Computed "
          f"once, after the one re-run, by scoreboard/tools/verdict_rerun.py (definitions in its docstring).", "",
          f"line_gain: {json.dumps(lg)}", "",
          f"Rule A (PROTOCOL section 6, decide() as released): **{rule_a_overall}**. Hidden test: "
          f"{ht_note}. scoreboard/champions.json is unchanged.", ""]
    if load:
        md += [f"Load: **{load['closing']}** (section 'Load beside the first run', line 4).", ""]
    md += [body, mark + f", cycle {CFG['cycle']})", "",
           "### Checks (all passed)", "",
           f"- Re-run job {CFG['rr_job']} exit 0; record {CFG['rr_record']}: both runs done, rc 0, 0 censored rows; it "
           f"returned exactly the changed boards ({', '.join(f'{sv} {len(es)}' for sv, es in changed.items())}), recomputed "
           "here from the first run and the bar; canary gate 20 of 20 with no false positive; eval_commit, suite, "
           "budget, hardware, KiCad, seed and input sha256 equal to the first run's.",
           "- Merged champion rows equal the bar files board by board and champions.json's sha256s; first-run summaries "
           "unchanged since the changed list was written; release eval/ clean at the release commit.",
           f"- A = runs/eval/{CFG['final_id']}/<suite>/summary.json (first run {CFG['first_id']}, job {CFG['first_job']}, "
           f"plus the re-run rows: every second row of a changed board comes from run {CFG['rr_id']}, job {CFG['rr_job']}). "
           "The re-run is a board-subset run (meta.subset); it is not published and not paired on its own."]
    if W:
        md += [f"- Window run {CFG['win_id']} (same job, third run): done, rc 0, 0 censored rows; it returned exactly the "
               f"{len(W['rec']['boards'])} window boards that were not re-run, under the first run's conditions (same checks). "
               "Its rows are in no merged summary, not in the changed list and not in the verdict."]
    md += ["", "### Gain rules (real boards decide; dev-v2 decides, dev-v1 guards)", ""]
    md += gain_lines(f"{dv}, decides", gains[dv])
    for sv in gains:
        if sv != dv:
            md += gain_lines(f"{sv}, information only", gains[sv])
    sy = nv["synthetic"]
    md += [f"- Synthetic guard (dev-v1, {sy['n']} boards): bar mean {f4(sy['bar_mean_T2'])}, {c} {f4(sy['use_mean_T2'])}, "
           f"difference {f4(sy['diff'], True)}; a fall of more than {sy['noise_floor']} is never a gain: "
           f"**{'fell' if nv['synthetic_fall'] else 'holds'}**." if sy else "- Synthetic guard: not measured.",
           f"- New T0 failures (either run): {', '.join(nv['new_T0_failures']) or 'none'}. New T1 failures (either run): "
           f"{', '.join(nv['new_T1_failures']) or 'none'}.",
           f"- Boards clean in all v16 runs and in 1 of {c}'s 2 runs (condition 4 only, not became unclean): "
           f"{', '.join(mixed) or 'none'}.",
           f"- **line_gain: {lg['verdict']}** ({lg['rule']}), against {lg['vs']}.", "",
           "### Rule A (decide() as released, A against the three champion runs)", ""]
    md += [dec_line(sv, d) for sv, d in decs.items()]
    md += [f"- Overall: **{rule_a_overall}**.", "", "### Without the error-row boards (arithmetic only, not a verdict)", ""]
    if not without:
        md.append(f"- No board has an evaluator error row in either {c} run ({sum(len(es) for es in by_suite.values())} "
                  "boards, both suites): without every board that has an evaluator error row in either run, line_gain is "
                  f"{lg['verdict']} and rule A is {rule_a_overall}, the verdict's own values (arithmetic only, not a verdict).")
    for w in without:
        wg = w["gain"]
        md += [f"- Without {', '.join(w['boards'])} ({w['label']}): line_gain would be {w['line_gain']['verdict']} "
               f"({w['line_gain']['rule']}); {wg['n']} real boards, bar mean {f4(wg['bar_mean_T2'])}, {c} "
               f"{f4(wg['use_mean_T2'])}, difference {f4(wg['diff'], True)}, needed {f4(wg['needed'], True)}; rules "
               f"1 / 2 / 3: {' / '.join(yn(v) for v in wg['rules'].values())}. Rule A would be "
               + "; ".join(f"{sv} {d['decision']} ({d['reason']}; T2 95% [{f4(d['bootstrap_T2'].get('lo'), True)}, "
                           f"{f4(d['bootstrap_T2'].get('hi'), True)}])" for sv, d in w["rule_A"].items())
               + f"; overall {w['rule_A_overall']}."]
    md += ["- How an evaluator error row should count is the human's decision (RFC pcb-g5x), not this report's; "
           "pcb-bmg has the diagnosis.", "",
           "### Prune rounds of the evaluator's legal-completion loop (every row of both runs; information)", ""]
    for sv, pr in prune.items():
        md.append(f"- {sv}: v16, {pr['champion_rows']} rows: {pr['champion_error_rows']} error rows, most rounds "
                  f"{pr['champion_max_prune_rounds']}, rows with 20 or more rounds {pr['champion_rows_20_or_more']}. {c}, "
                  f"{pr['candidate_rows']} rows: error rows {', '.join(pr['candidate_error_rows']) or 'none'}; most "
                  f"rounds in a scored row {pr['candidate_max_prune_rounds']}; rows with 20 or more rounds: "
                  f"{', '.join(pr['candidate_rows_20_or_more']) or 'none'}.")
    md += ["",
           "### The changed boards after the one re-run", "",
           "| suite | board | bar T2 | threshold | first run T2 | re-run T2 | Use T2 | delta | v16 clean runs | clean first / re-run | counted as |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for sv, es in changed.items():
        for e in es:
            r1, r2 = e["runs"]
            md.append(f"| {sv} | {e['board']} | {f4(e['bar_T2'])} | {f4(e['threshold'])} | {f4(r1['T2'])} | {f4(r2['T2'])} | "
                      f"{f4(e['use_T2'])} | {f4(e['delta'], True)} | {e['bar_clean_runs']} | {yn(r1['clean'])} / {yn(r2['clean'])} | "
                      f"{', '.join(e['counted']) or 'not confirmed by both runs'} |")
    for name in sorted(({eb} if eb else set()) | err_boards):
        eb_e = next((e for es in by_suite.values() for e in es if e["board"] == name), None)
        if not eb_e:
            continue
        md += ["", f"### {name}: first-run and re-run rows side by side", "",
               "| run | status | flags | T0 ok (board rule) | T1 | T2 | T3 | clean | prune rounds | deleted copper | runtime s | error |",
               "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for tag, r in zip(("first run", "re-run"), eb_e["runs"]):
            md.append(f"| {tag} | {r['status']} | {', '.join(r['flags']) or '-'} | {yn(r['T0'])} | {r['T1']} | "
                      f"{f4(r['T2']) if r['T2_measured'] else 'not measured (counts 0)'} | {r['T3']} | {yn(r['clean'])} | "
                      f"{r['prune_rounds']} | {r['deleted_copper']} | {r['runtime_s']} | {str(r['error'] or '-')[:90]} |")
        md.append(f"\nv16 bar on this board: T2 {f4(eb_e['bar_T2'])} in {S[dv]['bar']['n_runs']} runs.")
    md += ["", "### Boards with a run below the bar by more than the threshold (T2 loss split by tiers.detail)", ""]
    if not falls:
        md.append("None.")
    for k, v in falls.items():
        md.append(f"- {k} (fall in every run: {yn(v['fall_in_every_run'])}; bar T2 {f4(v['bar_T2'])}). Champion runs: "
                  f"{json.dumps(rnd(v['champion_runs'], 4))}. Candidate runs (fr_unrouted = connections Freerouting itself "
                  f"left open; unconnected_legal = open after the evaluator deleted illegal copper): "
                  f"{json.dumps(rnd(v['candidate_runs'], 4))}.")
    md += ["", "### Clean counts", ""]
    for sv, gs in cc.items():
        for gname, x in gs.items():
            md.append(f"- {sv} {gname} ({x['boards']} boards): v16 clean by run {x['champion_clean_by_run']}, in all runs "
                      f"{x['champion_clean_in_all_runs']}; {c} clean in its first run {x['candidate_clean_first_run']}, in "
                      f"every run it has {x['candidate_clean_in_every_run']}.")
    md += ["", "### Width scan of new copper (tracks not in the input board; e5 also checks width itself)", ""]
    for k, w in width.items():
        md.append(f"- {k}: {w['boards_scanned']} boards scanned ({w['inputs_found']} with their input found), "
                  f"{w['new_tracks']} new tracks, boards with a new track under 0.1 mm: {len(w['flagged_below_0.1mm'])}"
                  f"{' (' + ', '.join(w['flagged_below_0.1mm'][:6]) + ')' if w['flagged_below_0.1mm'] else ''}; new tracks of "
                  f"0 mm: {w['new_zero_width']}.")
    md += ["", "### Time and load (caveat)", ""]
    for sv, t in timing.items():
        md.append(f"- {sv}: first run {json.dumps(t['first_run'])}; re-run {json.dumps(t['re_run'])}; runtime of the "
                  f"re-run boards {json.dumps(t['re_run_boards_runtime_s'])}.")
    md += [f"- {x}" for x in CFG.get("load_notes", [])]
    if load:
        cw, mt, l4 = load["cpu_per_wall"], load["means_T2"], load["line_4"]
        md += ["", "### Load beside the first run (LOAD WINDOW paragraph of the task, fixed before any v21 row existed)", "",
               "1. Readings. " + " ".join(load["readings"]) + " Job record (" + CFG["first_record"] + "): "
               + "; ".join(f"{k} run load at start {json.dumps(v['load_start'])}, at end {json.dumps(v['load_end'])}"
                           for k, v in load["job_record"].items()) + ".",
               f"2. CPU use of the job. The dev-v2 run: wall {cw['candidate_wall_s']} s, cpu {cw['candidate_cpu_s']} s, "
               f"cpu_s / wall_s = {cw['candidate']:.2f}. The bar's three runs: wall {cw['champion_wall_s']} s, ratio "
               f"{', '.join(f'{x:.2f}' for x in cw['champion'])}. "
               + ("The v21 ratio is above 2: v21 itself uses more CPUs than v16, so the job is a possible source of the load."
                  if cw["candidate_above_2"] else
                  "The v21 ratio is not above 2: these numbers do not show v21 itself using more CPUs."),
               f"3. The {load['window_boards']} window boards ({load['window']}, {load['window_file']}, from file times only), "
               f"{load['window_boards_re_run']} of them re-run as changed boards (second row from {CFG['rr_id']}), the other "
               f"{load['window_run']['boards']} routed once more by the window run {CFG['win_id']} (job {CFG['rr_job']}; wall "
               f"{load['window_run']['wall_s']} s). Mean T2 of the window boards: bar {f4(mt['window_bar'])}, first rows "
               f"{f4(mt['window_first_rows'])}, second rows {f4(mt['window_second_rows'])}; of the other "
               f"{len(out_w)} boards: bar {f4(mt['outside_bar'])}, first rows {f4(mt['outside_first_rows'])}. Clean window "
               f"boards: first rows {load['clean']['window_first_rows']}, second rows {load['clean']['window_second_rows']}. "
               f"Runtime of the window boards: first rows {load['runtime_s']['window_first_rows']} s, second rows "
               f"{load['runtime_s']['window_second_rows']} s, v16's mean {load['runtime_s']['window_champion_mean']} s. Boards "
               f"whose two rows differ in T2 or clean: {len(load['rows_differing'])} "
               f"({', '.join(load['rows_differing']) or 'none'}).", "",
               "| window board | bar T2 | spread | first row T2 | clean | runtime s | second row from | T2 | clean | runtime s |",
               "|---|---|---|---|---|---|---|---|---|---|"]
        for t in load["table"]:
            md.append(f"| {t['board']} | {f4(t['bar_T2'])} | {f4(t['spread'])} | {f4(t['first']['T2'])} | {yn(t['first']['clean'])} | "
                      f"{t['first']['runtime_s']} | {'-rr' if t['re_run'] else '-win'} | {f4(t['second']['T2'])} | "
                      f"{yn(t['second']['clean'])} | {t['second']['runtime_s']} |")
        ag4 = l4["gain"]
        md += ["",
               f"4. With each window board's second row alone in place of its verdict value (arithmetic only, not a verdict): "
               f"line_gain {l4['line_gain']['verdict']} ({l4['line_gain']['rule']}); dev-v2 mean T2 {f4(ag4['use_mean_T2'])} "
               f"against {f4(ag4['bar_mean_T2'])}, difference {f4(ag4['diff'], True)}, needed {f4(ag4['needed'], True)}; rules "
               f"1 / 2 / 3: {' / '.join(yn(v) for v in ag4['rules'].values())}. Rule A {l4['rule_A_overall']} (dev-v2 "
               f"{l4['rule_A']['decision']}: {l4['rule_A']['reason']}; won / lost / tied {l4['rule_A']['wins']} / "
               f"{l4['rule_A']['losses']} / {l4['rule_A']['ties']}; T2 95% [{f4(l4['rule_A']['bootstrap_T2'].get('lo'), True)}, "
               f"{f4(l4['rule_A']['bootstrap_T2'].get('hi'), True)}]).", "",
               f"**{load['closing']}**."]
    if pres:
        md += ["", "### Load beside the re-run job", "",
               f"- /proc/pressure/cpu, some total: {pres['launch'][1]} at {pres['launch'][0]} (launch; uptime "
               f"{pres['uptime_launch']}) and {pres['lead'][1]} at {pres['lead'][0]} (lead's reading, 65 s after the exit "
               f"code and before any builder step; uptime {pres['uptime_lead']}): {pres['lead'][1] - pres['launch'][1]} us in "
               f"{pres['minutes']:.1f} min = {pres['rate_s_per_min']:.3f} s per minute (calm rate {pres['calm']}, limit "
               f"{pres['limit']}, not calibrated): "
               + ("**CPU contention beside the re-run job, time not known**." if pres["above_limit"] else "under the limit.")
               + f" 1-minute load in the job record at each run's start and at the end: {json.dumps(pres['job_record_load'])}.",
               f"- After the builder's step (pcb-mk6 routed between the job's end and this step; held against no limit): "
               f"{pres['referee'][1]} at {pres['referee'][0]} (Referee, uptime {pres['uptime_referee']}), "
               f"{pres['after_builder_rate_s_per_min']:.2f} s per minute since the lead's reading. This step routed nothing."]
    if vt:
        md += ["", "### The boards of v20's changed list under v21 (informational, v20's verdict stands)", "",
               "| suite | board | v16 bar T2 | v20 T2 (its rows) | v21 T2 (its rows) |", "|---|---|---|---|---|"]
        for x in v20_rows:
            md.append(f"| {x['suite']} | {x['board']} | {f4(x['bar_T2'])} | {f4(x['v20_T2'])} "
                      f"({', '.join(f4(y) for y in x['v20_T2_by_run'])}) | {f4(x['v21_T2'])} "
                      f"({', '.join(f4(y) for y in x['v21_T2_by_run'])}) |")
        md.append("\nv20's T2 is the mean of its rows in runs/eval/" + vt["final_id"] + " (an error row counts 0); v21's is its Use value.")
    md += ["", "### Reading (the only text written after the numbers were seen)", ""]
    md += [f"- {x}" for x in CFG["reading"]]
    md += ["", "### Files", "",
           f"- {CFG['report']}.json (this report's numbers), {CFG['boards_out']} (every board, both suites), "
           f"runs/eval/{CFG['final_id']}/{{dev-v2,dev}}/summary.json (A), runs/eval/{CFG['bar_id']}/{{dev-v2,dev}}/summary.json (B)."]

    for out, text in final_docs.items():
        if not out.exists():
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(text)
    (MAIN / CFG["boards_out"]).write_text(json.dumps(rnd({"per_board": by_suite, "rule_A_per_board": per_board}), indent=1) + "\n")
    (MAIN / (CFG["report"] + ".json")).write_text(json.dumps(report, indent=1) + "\n")
    report_md.write_text("\n".join(md) + "\n")
    if draft.exists():
        draft.unlink()
    ev = MAIN / "scoreboard/evaluated.txt"
    lines = ev.read_text().splitlines()
    if CFG["evaluated_line"] not in lines:
        ev.write_text("\n".join(lines + [CFG["evaluated_line"]]) + "\n")
    if a.out_summary:
        (MAIN / a.out_summary).write_text(json.dumps(summary) + "\n")
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
