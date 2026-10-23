#!/usr/bin/env python3
"""e11 noise floor on dev-v2-rs2 from the three stored e11 runs of the router champion fr-keepout@v40 (pcb-gpui part 1;
program.md "Plateau and pivot rules": after a champion change, A/A runs of the champion on the suite).

usage: uv run python scoreboard/tools/noise_e11.py [--check]      (--check writes nothing)

A twin of scoreboard/tools/noise_e7.py: it loads a private copy of scoreboard/tools/noise_e6.py (which loads
noise_e5.py: spread, censoring, SE, floor = max(2.5 x SE, 0.005), DRC-cap flags, the evaluator's own aggregate and
board rules), unchanged, under the e11 names. The rows are runs/eval/fr-keepout@v40-e11-r{1,2,3}/dev-v2-rs2, made by
eval/jobs/aa_runs.py from the e11 release worktree (88a24b80) as v40's screen run (r1, job e11-v40-r1) and its two
confirm runs (r2, r3, job e11-v40-r23), Referee pcb-16b5; job records runs/referee/pcb-16b5/record{,_r23}.json. The
same command, release, suite, seed and pinned CPUs in all three, so they are three A/A runs of the champion. Nothing
is routed or scored here.

Changed from the e6 core: the names below, BESIDE (no other job ran; see jobs_beside.py) and LOAD_WINDOWS (e6's
window of 2026-10-10 does not apply: empty), and the sentences of the e6 report that name e6's runs, 300 s or the e6
step numbers (REWORD; a required sentence that is missing stops the tool). Writes scoreboard/noise/e11-dev-v2-rs2.json
and REPORT. A rerun writes the same bytes. Prints one JSON line; exit 1 and no files if a check fails.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ROOT = REPO  # run folders and outputs (tests move this one only)

RELEASE = "e11"
RELEASE_COMMIT = "88a24b80"  # eval/RELEASES e11 release commit = each run's eval_commit (aa_runs.py release worktree)
EVAL_TREE = "88a24b80"
CHAMPION = "fr-keepout@v40"
ROUTER_COMMIT = "da9944fc"
RUN_IDS = ["fr-keepout@v40-e11-r1", "fr-keepout@v40-e11-r2", "fr-keepout@v40-e11-r3"]
SUITES = {"dev-v2-rs2": ("dev-v2-rs2", 56)}  # label -> (run_suite folder, expected rows)
RECORD_DIR = "runs/referee/pcb-16b5"
RECORDS = ["record.json", "record_r23.json"]
JOB = "e11-v40-r1-20261022-075056 (run 1) and e11-v40-r23-20261022-101621 (runs 2 and 3)"
TASK = "pcb-gpui"
REPORT = "scoreboard/reports/2026-10-22-e11-noise-floor-dev-v2-rs2.md"
GENERATED_BY = "scoreboard/tools/noise_e11.py (arithmetic: scoreboard/tools/noise_e6.py and noise_e5.py, unchanged)"
JOB_CPUS = "8-15,24-31"  # both job records: affinity [8..15, 24..31], pinned true
OTHER_CPUS = "0-7,16-23"
BESIDE: list = []
LOAD_WINDOWS: dict = {}
NAMES = ("ROOT", "RELEASE", "RELEASE_COMMIT", "EVAL_TREE", "CHAMPION", "ROUTER_COMMIT", "RUN_IDS", "SUITES",
         "RECORD_DIR", "RECORDS", "JOB", "TASK", "REPORT", "GENERATED_BY", "JOB_CPUS", "OTHER_CPUS", "BESIDE",
         "LOAD_WINDOWS")

SAYS = [
    "The 3 runs are fr-keepout@v40's runs under e11 on dev-v2-rs2 that made it the provisional router champion "
    "(Referee pcb-16b5 screen and confirm, pcb-d5az promotion): run 1 = job e11-v40-r1 (07:50:56 to 10:02:55 on "
    "2026-10-22), runs 2 and 3 = job e11-v40-r23 (10:16:21 to 14:40:16). One command (router commit da9944fc), the e11 "
    "release worktree (88a24b80), seed 0, 600 s a board, one board at a time, CPUs 8-15,24-31 pinned in all three. "
    "They are read here as the champion's A/A runs; nothing new is routed.",
    "Censored rows (killed at the wall cap: row status timeout or cpu.json status started) are listed and never "
    "scored, as in every earlier noise file.",
    "E0: the dev runner keeps no KiCad DRC JSON in a board folder (pcb-9v24); each board keeps its routed file and "
    "tier vector. A DRC JSON backfill for these three runs is not part of this step.",
]
REWORD = [  # (old, new, required)
    ("three A/A runs ({TASK} step 2)",
     "three runs (its e11 screen and confirm runs, Referee pcb-16b5, read as A/A runs; {TASK} part 1)", True),
    ("(the bar and the champion file are {TASK} step 3)",
     "(the champion file was written by pcb-d5az; re-runs of the noisy boards for the bar are {TASK} part 2, held "
     "by the lead)", True),
    ("300 s per board", "600 s per board", True),
    ("Built from the stored rows by scoreboard/tools/noise_e6.py; files scoreboard/noise/e11-dev-v2.json "
     "and e11-dev-v1.json.",
     "Built from the stored rows by scoreboard/tools/noise_e11.py (arithmetic: noise_e6.py and noise_e5.py, "
     "unchanged); file scoreboard/noise/e11-dev-v2-rs2.json.", True),
    ("| at 300 s or over |", "| at 600 s or over |", True),
    ("None in the 6 runs: step 3 is not held back by this rule.", "None in the 3 runs.", False),
    ("STOP before step 3: the lead reads these rows first.", "The lead reads these rows before part 2.", False),
    ("Times are those of the notes named, not measured by this script.",
     "No other tools/gpu-run job ran from 07:50:56 to 14:40:16 on 2026-10-22 (runs/referee/pcb-gpui/jobs_beside.py "
     "reads the job folders); other roles' cycle steps may have run short commands on the other CPUs, not recorded "
     "per minute here.", True),
    ("rows at or over 300 s", "rows at or over 600 s", True),
    ("boards at or over 300 s", "boards at or over 600 s", True),
    ("; the DRC JSON is not kept (open since e5, pcb-eur).",
     "; the DRC JSON is not kept (the dev runner keeps none, pcb-9v24; not backfilled for these runs).", False),
    ("scoreboard/champions.json ({TASK} step 3)", "scoreboard/champions.json (written by pcb-d5az, not changed here)",
     True),
]
TABLE_HEAD = "| suite | group | boards |"


def preface() -> list:
    return ["## How the 3 runs are made", ""] + [f"- {s}" for s in SAYS] + [""]


def reword(text: str) -> str:
    """The core's report with the e6-only sentences replaced; fails if a required one is not found exactly once."""
    for old, new, required in REWORD:
        old, new = old.replace("{TASK}", TASK), new.replace("{TASK}", TASK)
        n = text.count(old)
        if n > 1 or (required and n != 1):
            raise SystemExit(f"noise_e11: the core report holds {n} of: {old}")
        text = text.replace(old, new)
    lines = text.split("\n")
    at = [i for i, ln in enumerate(lines) if ln.startswith(TABLE_HEAD)]
    if len(at) != 1:
        raise SystemExit("noise_e11: the core report's first table was not found once")
    return "\n".join(lines[:at[0]] + preface() + lines[at[0]:])


def load_core():
    """A private copy of noise_e6.py under the e11 names (noise_e6 itself, and the tests that import it, stay e6)."""
    spec = importlib.util.spec_from_file_location("_noise_core_e11_over_e6", Path(__file__).with_name("noise_e6.py"))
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
