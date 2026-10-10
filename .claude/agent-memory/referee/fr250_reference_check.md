---
name: fr250-reference-check
description: Result and method of the Freerouting 2.5.0 vs 2.4.1 check under e5 on dev-v2 (pcb-14j), and the pattern for a reference-against-reference verdict from stored runs
metadata:
  type: project
---

Plain Freerouting 2.5.0 is NOT better than plain 2.4.1 on dev-v2 under e5 (2026-10-10, pcb-14j): mean T2 0.84593
(2 runs) against 0.87260 (1 run), 10 boards up and 24 down past max(.03, 3 x v16 spread), clean 5 against 10, mean
T3 doubled. It is better on shorts (0 against 15), has no pruning error row (pcb-bmg board scores 0.910), and uses
about 4.5 CPU seconds per wall second although the spec asks for 1 thread. Its two runs differ on 1 of 56 boards.
Report: scoreboard/reports/2026-10-10-freerouting-2.5.0-e5.md; generator scoreboard/tools/fr250_e5.py.

**Why:** program.md lets a router version switch to 2.5.0 only after the Referee shows it better under KiCad DRC;
this was the check required before fr-keepout freezes. A keepout version on 2.5.0 was never measured.

**How to apply:**
- If the lead asks again about 2.5.0 (new build, dev-v1, or inside fr-keepout), this result covers plain 2.5.0
  build 2026-10-05 on dev-v2 only; the synthetic guard was not measured.
- Pattern for any verdict from stored runs: write the rule definitions (thresholds, what "confirmed by the re-run"
  means with 2 runs, what a new T0/T1 failure is) in the generator's docstring before reading a row; keep the
  free-text reading in one constant written afterwards and say so in the report. Reuse rows_e5.read_run (all run
  checks) by `import rows_e5 as R`. See [[noise-floor-files]], [[bar-pairing-rerun]].
- An error row on the reference side inflates the challenger's mean difference: always give the mean without the
  error boards ("arithmetic only") with its own paired interval; here it moved -0.027 to -0.044 and the interval
  off 0.
- "Freerouting printed the version" = the line `Freerouting v2.5.0` in <board>/s0/fr-work/freerouting.log, not
  the wrapper's freerouting_version in candidate.log (that is the requested version). Check all boards; it is cheap.
- Report CPU next to wall time for router comparisons (cpu.json per board): the budget is wall time.
