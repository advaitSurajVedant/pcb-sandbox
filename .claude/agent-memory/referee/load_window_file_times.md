---
name: load-window-file-times
description: How to tell which boards of a suite run were routed during a load spike, from file times only, before any row is read
metadata:
  type: project
---

A suite run's board folder (`<run>/<suite>/<board>/s0/...`) holds only the candidate's files: its newest file
(cpu.json, candidate.log) is the candidate's end. The evaluator scores the board afterwards and writes nothing in
the board folder (only results.jsonl one level up), so the gap before the next folder's first file (1 to 62 s on
dev-v2) is scoring time. Folder mtimes alone are not the end time (they show the last entry created).

`scoreboard/tools/load_window.py --run-dir .. --suite .. --window START END --out ..` makes the list with os.walk and
lstat (opens nothing), refuses to overwrite it, and `--check` recomputes it. Folders under runs/wt/<job>/runs/eval/
are readable while the job runs; a list is final once a board that starts after the window's end exists.

**Why:** pcb-pfo (2026-10-10): load average 30 beside the v21 scoring job for about 15 min; the lead fixed the
window rule before any row existed, so the list had to come from clock times, not from scores.

**How to apply:** when a load caveat needs a board list, make it from file times before publishing rows, and run
`--check` again in the step that publishes. See [[gpu-run-detached-eval]] and [[sandbox-pid-namespaces]] (ps cannot
show who made the load).
