---
name: load-window-file-times
description: How to tell which boards of a suite run were routed during a load spike, from file times only, before any row is read; where to run the --check after the job has removed its worktree; the window run as an extra run of the re-run job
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

After the job ends with every run passed, eval/jobs/aa_runs.py removes its worktree, so runs/wt/<job>/... is gone.
Run `--check` on the copy the job made, `runs/eval/<run id>/<suite>` (shutil.copytree keeps file times): it printed
"check": "same" for v21 (2026-10-10). The pairing tool then needs its own release worktree
(`git worktree add --detach runs/wt/<name> <release commit>`, removed before the launch of the re-run job).

The window run is one more run of the re-run job: a spec copy with its own id (`<cand>-win`), suite dev-v2,
"boards" = window boards minus the changed list, placed after the -rr runs (runs/referee/e5-aa/make_rr_v21.py,
job6.json). Its rows never enter the verdict, the changed list or a merged summary.

**Why:** pcb-pfo (2026-10-10): load average 30 beside the v21 scoring job for about 15 min; the lead fixed the
window rule before any row existed, so the list had to come from clock times, not from scores.

**How to apply:** when a load caveat needs a board list, make it from file times before publishing rows, and run
`--check` again in the step that publishes (on the runs/eval copy if the worktree is gone). See
[[gpu-run-detached-eval]], [[bar-pairing-rerun]] and [[sandbox-pid-namespaces]] (ps cannot show who made the load).
