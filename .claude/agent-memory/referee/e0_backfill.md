---
name: e0-backfill
description: How the KiCad DRC JSON of already scored rows is kept after the fact (E0) and recounted against the stored T1/T3 - tools for e5 and e10, layout, what the check proves, traps (pcb-eur e5; pcb-9v24 e10 v37 r1 + v34 r1 done 10-22)
metadata:
  type: project
---

**e10 form (pcb-9v24, CLOSED 10-22):** `scoreboard/tools/e0_backfill_e10.py` makes e10's WHOLE metrics.tiers() call
(refill, designer split, tile completion are e10 steps: never re-written) on a temp copy of the stored routed board,
with eval.drc.run wrapped only to add keep_json (first call = <board>.drc.json, later = <board>.more/<k>.json).
Tree = `git worktree add --detach <dir> 6be720d5` (works in-session); guard = e10_tree_rule.decide(tree files, MAIN's
eval/RELEASES) content "e10" (a 6be720d5 tree lacks its own record line). Case inputs from the tree's rs_cases.cases()
(the run folder's s0/ lacks designer.json/required.json; tiers() reads them beside the CASE input). v37 r1 + v34 r1:
112/112 same in the whole tier vector + detail, 29 s and 83 s. A new e10 run = one RUNS line; e11 runs need an e11 rule.

E0 for released rows is made after the fact by `scoreboard/tools/e0_backfill.py --tree <release tree>` (pcb-eur,
2026-10-11): it replays the first DRC of metrics.tiers() on each stored routed board with the release's own
functions, keeps the raw JSON in `runs/eval/<run>/e0/<suite>/<board>.drc.json` plus `e0/index.json`, and compares
the recounted T1 and T3 with the stored row. e5: 1070 rows of 11 runs, 1067 of 1067 same, 3 stored error rows.
94 s for 1070 boards with 8 KiCad at a time on CPUs 8-15,24-31; `--check` (no KiCad) 31 s.

**Why:** the suite runner never passed keep_json (not in e5, not in e6), so published rows had no DRC JSON although
the brief asks for it. The routed boards are kept, so nothing was lost, only not written down.

**How to apply:**
- T1 and T3 of a row come from the FIRST DRC of the stored board, before pruning; only T2 needs the pruning
  rounds. So a recount from one DRC must equal the row's T1 and T3 exactly (the docstring of the older
  runs/referee/joint-search-v1-e6/keep_e0.py says the counts "can be higher": wrong for T1 and T3).
- An error row still stores detail.error_types of its first DRC: compare those when T1 and T3 are null.
- The release tree need not be a new worktree: `runs/eval/_trees/<router>-eval-<commit>` works once its eval/
  files and tools/kicad-cli are checked blob by blob against the release commit (the tool stops otherwise).
- Show that the check can fail: count rows with T3 above 0, and pair one run's recount with another run's rows
  of the same version (it differed on 5, 4 and 2 rows). runs/referee/eur/verify.py does both.
- The tool's RELEASE and RUNS are constants (e5). For e6 it needs a --release option and a run table; e5 and e6
  differ in two lines of metrics.py. `--summary` ALONE is the no-KiCad mode: it runs no DRC.
- A bead that says "next to each board" still gets the e0/ folder: see [[gate-reading-stored-rows]] and
  [[load-window-file-times]]. Say the departure in the report.
- KiCad beside a scoring job: write the window into that job's bead at once (no rule says when a run is dropped
  for load).
