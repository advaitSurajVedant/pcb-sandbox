---
name: gate-reading-stored-rows
description: How a gate reading from a finished job's stored rows is done (joint-search-v1 gate 1, pcb-axx step 2) - script order, E0 keeper, where E0 files go, what the load list really selects
metadata:
  type: project
---

A gate reading from stored rows (no routing) is four scripts in runs/referee/joint-search-v1-e6/, run in order:
read_rows.py (rules in the docstring before rows; load list, classes, time lists, loop counters -> read.json),
check_rows.py (rows = manifest, stored routed sha = row sha, v21 A/A table -> check.json), keep_e0.py,
make_report.py (copies numbers only; asserts 0 failures and 0 error rows before it writes PASS).
Copy and edit the run id for the next line's gate.

**Why:** pcb-axx step 2 (2026-10-10) fit in one step only because nothing had to be re-run; the scripts are the
reusable part. Result then: joint-search@v1-e6 gate 1 reading PASS, dev-v2 mean T2 .951597, 36 at T2 = 1, clean 18,
kept move on 5 boards; rows labelled e6 while eval/VERSION = e7 (release-name letter open).

**How to apply:**
- E0 keeper = `drc.run(routed, rules_from=input, severity_overrides=metrics.POLICY, keep_json=dest)` (the call
  eval/e2e.py keep_routed_drc makes). 153 boards take about 10 s with 8 workers on CPUs 8-15,24-31. First check
  `git diff --stat <release> HEAD -- eval/drc.py eval/metrics.py` is empty, or run it from a release worktree.
- Put E0 files in `<run>/e0/<suite>/`, never inside a board's s0 folder: the load-window tools read the board
  folder's newest file time ([[load-window-file-times]]), and the lead counts board folders with ls.
- E0 doubles as a recount: stored-board shorts and error count equalled the rows' T1 and T3 on 153 of 153.
- The load list by cpu.json (load above 6 at start or end) is not the list a folder-time guess gives: the guess
  named 5 boards, the rule selected 6 and only 3 were the same. Always list by the rule, then say which guessed
  boards are off it, with their values.
- candidate.log of joint-search has no sets_planned field when the loop never plans (15 dev-v2 boards, state0_s
  212 to 264 s): report "field absent" as its own count, not as 0.
- dev (dev-v1) = 7 real + 90 synthetic boards (ids starting synth-).
- A multi-line `uv run python -c` chained with `;` to other commands is refused as a compound command
  ([[bash-permission-check]]): put the check in a script file at once. Never print a Counter over a manifest
  field you have not looked at (it printed 97 paths).
