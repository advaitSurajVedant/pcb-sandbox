#!/usr/bin/env python3
"""e7 noise floors from the three composed runs of fr-keepout@v21 (pcb-cead; release e7 step 3; program.md
"Plateau and pivot rules").

usage: uv run python scoreboard/tools/noise_e7.py [--check]      (--check writes nothing)

A twin of scoreboard/tools/noise_e6.py: it changes the row source and the release label only (bead rule R1). It
loads a private copy of noise_e6.py (which loads noise_e5.py: spread, censoring, SE, floor = max(2.5 x SE, 0.005),
DRC-cap flags, the evaluator's own aggregate and board rules) under the e7 names. The rows are the composed runs
runs/eval/fr-keepout@v21-e7-c{1,2,3}/{dev-v2,dev} that scoreboard/tools/compose_e7.py writes by the rule fixed
before any e7 row existed (runs/referee/e7-rescore/PLAN.md lines 22-39). Nothing is routed or scored here.

Writes scoreboard/noise/e7-dev-v2.json, scoreboard/noise/e7-dev-v1.json and REPORT. A rerun writes the same bytes.
The windows of BESIDE and LOAD_WINDOWS are noise_e6.py's, unchanged: they describe the routing of 2026-10-10, which
is the routing of every row scored again (per-board times come from the routing's own cpu.json through the links
of the composed folders). CHECKS_REPLACED lists the checks of the e6 tool that cannot hold, or cannot fail, for a
row scored again, and what stands in for each (bead rule R2). Prints one JSON line; exit 1 if a check fails.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ROOT = REPO  # run folders and outputs (tests move this one only)

RELEASE = "e7"
RELEASE_COMMIT = "fdd5eef"  # eval/RELEASES e7 release commit = the fresh runs' eval_commit
EVAL_TREE = "fdd5eef"
CHAMPION = "fr-keepout@v21"
ROUTER_COMMIT = "f5d8428"
RUN_IDS = ["fr-keepout@v21-e7-c1", "fr-keepout@v21-e7-c2", "fr-keepout@v21-e7-c3"]
SUITES = {"dev-v2": ("dev-v2", 56), "dev-v1": ("dev", 97)}  # label -> (run_suite folder, expected rows)
RECORD_DIR = "runs/referee/e7-step3"
RECORDS = ["composed-record.json"]
JOB = ("e6-aa-j1-20261010-094152 (the routing of every row scored again) and e7-fresh-j1-20261011-083340 (the 2 "
       "fresh boards of dev-v2)")
TASK = "pcb-cead"
REPORT = "scoreboard/reports/2026-10-11-e7-noise-floor.md"
GENERATED_BY = ("scoreboard/tools/noise_e7.py (rows: scoreboard/tools/compose_e7.py; arithmetic: "
                "scoreboard/tools/noise_e6.py and noise_e5.py, unchanged)")
NAMES = ("ROOT", "RELEASE", "RELEASE_COMMIT", "EVAL_TREE", "CHAMPION", "ROUTER_COMMIT", "RUN_IDS", "SUITES",
         "RECORD_DIR", "RECORDS", "JOB", "TASK", "REPORT", "GENERATED_BY")

SAYS = [
    "Composed runs stand in for the 3 A/A runs by letter A of the pad-model request "
    "(comms/rfc/2026-10-11-pad-model-drill-offset.md, accepted 2026-10-11): composed run N = the rows of fresh run N "
    "on pcbench__prog-cc-100mA_prog-cc-100mA and pcbench__badge2016_Badge_init + on each of the other 54 dev-v2 "
    "boards the row of stored run fr-keepout@v21-e6-aaN scored again under e7; on dev-v1 all 97 rows are stored rows "
    "scored again. N was written down before the fresh job was launched (runs/referee/e7-fresh/numbering.json).",
    "eval/baselines/publish.status calls the 2-board fresh runs \"informational (canary gate skipped or board "
    "subset)\": no fresh run is a suite run by itself; only the composed runs are read here.",
    "On 54 of dev-v2's 56 boards and on all 97 dev-v1 boards the e7 floor is e6's routing scored again (no new "
    "routes); only 2 dev-v2 boards have fresh routes. The spread of a board scored again is the spread of the same "
    "three routed boards as under e6, read by the e7 scorer.",
    "E0 is met for the tier vector only: the re-score keeps each board's whole tier vector (tiers-full.json) and "
    "not KiCad's DRC JSON (pcb-37dp).",
]
CHECKS_REPLACED = [
    "Job record of the run (status done, rc 0, router commit): a composed run has no job. Replaced by the records of "
    "the stored routing run and of the fresh run (both done, rc 0, router f5d8428, nothing censored; checked by "
    "compose_e7.py, carried in runs/referee/e7-step3/composed-record.json). Wall time, CPU time and load of a run "
    "are the stored routing run's.",
    "compare.aggregate of the rows = the run's stored summary aggregate: a composed summary's aggregate is computed "
    "by compose_e7.py from the same rows, so here the check cannot fail. Replaced, per row scored again, by its "
    "table.json row (exit 0, evaluator e7, cap 200, the three sha_ok flags true), the child's input and routed "
    "sha256 equal to the stored row's, and the child's tier vector equal to tiers-full.json on T0 to T5, clean_pass "
    "and flags; per fresh row by the fresh run's own results.jsonl row (evaluator e7, the stored row's input).",
    "eval_commit of each run = the release commit: the composed summary carries the fresh run's eval_commit. For the "
    "rows scored again it is replaced by the re-score table's head: eval/ there differs from fdd5eef in "
    "eval/RELEASES only and git status of eval/ was empty.",
    "Canary gate of the run: the composed summary carries the gate of fresh run N (the e7 scorer's gate); a re-score "
    "runs no gate of its own.",
    "cpu.json per board: not replaced. Each composed board folder links to the folder of the routing run that made "
    "the board, so CPU time, wall time, start, end and load are the routing's own (2026-10-10 for a row scored "
    "again, 2026-10-11 for a fresh row).",
]
REWORD = [
    ("three A/A runs ({TASK} step 2)", "three composed runs ({TASK}; release e7 step 3)"),
    ("(the bar and the champion file are {TASK} step 3)", "(the bar and the champion file: scoreboard/tools/rows_e7.py)"),
    ("the runs import eval from the job's worktree at that commit",
     "the fresh runs' commit; the rows scored again were scored at the head in each summary's meta.composed"),
    ("Built from the stored rows by scoreboard/tools/noise_e6.py",
     "Built from the composed rows by scoreboard/tools/noise_e7.py"),
    ("scoreboard/champions.json ({TASK} step 3)", "scoreboard/champions.json (scoreboard/tools/rows_e7.py)"),
]
TABLE_HEAD = "| suite | group | boards |"


def preface() -> list:
    return (["## How the 3 runs are made", ""] + [f"- {s}" for s in SAYS] + ["", "Checks replaced (rule R2 of the task):", ""]
            + [f"- {s}" for s in CHECKS_REPLACED] + [""])


def reword(text: str) -> str:
    """The core's report with the sentences that are wrong for composed runs replaced; fails if one is not found."""
    for old, new in REWORD:
        old, new = old.replace("{TASK}", TASK), new.replace("{TASK}", TASK)
        if text.count(old) != 1:
            raise SystemExit(f"noise_e7: the core report holds {text.count(old)} of: {old}")
        text = text.replace(old, new)
    lines = text.split("\n")
    at = [i for i, ln in enumerate(lines) if ln.startswith(TABLE_HEAD)]
    if len(at) != 1:
        raise SystemExit("noise_e7: the core report's first table was not found once")
    return "\n".join(lines[:at[0]] + preface() + lines[at[0]:])


def load_core():
    """A private copy of noise_e6.py under the e7 names (noise_e6 itself, and the test that imports it, stay e6)."""
    spec = importlib.util.spec_from_file_location("_noise_core_e7_over_e6", Path(__file__).with_name("noise_e6.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    for name in NAMES:
        v = globals()[name]
        setattr(m, name, list(v) if isinstance(v, list) else dict(v) if isinstance(v, dict) else v)
    base = m.report
    m.report = lambda res: reword(base(res))
    return m


def main() -> int:
    return load_core().main()


if __name__ == "__main__":
    sys.exit(main())
