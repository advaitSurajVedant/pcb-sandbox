---
name: review-print-only-check-rerun-with-system-python
description: REVIEW of a builder check script that only prints (no output file) - rerun it with /usr/bin/python3 when it imports pcbnew; gpu-run jobs run in the main repo
metadata:
  type: feedback
---
A builder check whose script prints its JSON and stores no file (run card has no result field) is verified by
rerunning it: `timeout 300 /usr/bin/python3 scripts/<check>.py` (pcbnew lives in KiCad's system python; `uv run`
fails with ModuleNotFoundError). pcb-ldt0 step 5 (10-21): 2 boards, about 20 s.

Also: tools/gpu-run makes no worktree; a builder job script's ROOT is the main repo, so it can read
runs/eval/<run id>/ directly. Only the Referee's eval/jobs/aa_runs.py routes inside runs/wt/<name>/.

**Why:** the builder's claim "order differs on both boards" was the gate for launching the job; no file held it.
**How to apply:** when a step's gating claim lives only in a handoff, rerun the printing script (cheap) before
the ledger says the next step stands. Related: [[review-lever-zero-check-designer-layout-before-park]].
