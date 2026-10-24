---
name: plan-builder-one-task-per-step-block-the-other
description: PLAN rule when a "same session, then do task B" note gets skipped twice — the builder works only its in-progress task; reopen + block task A so B is the only ready one; gate launch tasks on observable checks, not marker files
metadata:
  type: feedback
---
The builder works one task per step: it takes its in-progress task first and ignores "same session, then task B" notes. E072 (pcb-zrc0) went unrun two cycles while pcb-4vdk stayed in progress (10-24).

**Why:** the work protocol says start = your in-progress task, else bd ready --claim. A note on B is never read while A is in progress.

**How to apply:** when B must run this step, `bd update A -s open` + `bd dep add A <blocker>` (blocker = the job launch task) so B is the only ready builder task; put any one-call side action for A (a gpu-run launch) as "call 1" in B's notes.
Also: a Referee launch task gated on a marker file the builder's spec never asked for gets refused (pcb-hnsi, dry_ok.txt). Gate launches on checks the Referee can run itself (git status router/ clean, --dry prints with no traceback), and give a "launch only if gpu-run --status lacks it" safety-net form. See [[plan-router-script-launch-by-referee-same-cycle]].
