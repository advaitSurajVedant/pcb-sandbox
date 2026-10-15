---
name: plan-screen-gain-confirm-without-champion-reruns
description: PLAN when a version reads a gain on its one screen run: confirm with 2 more runs of it only, the champion's one run counts as every run; check the hidden-test scorer supports the release first
metadata:
  type: feedback
---
At PLAN c20261015-095502 v25 read 37 vs v21 32 of 56 (my informational e9 table). I ordered the confirm as ONE job
of v25 runs r2+r3 only (the champion's single e9 run counts as "every run": stricter for the candidate, and halves
the job), launched in the step that publishes the table (no extra launch step), and the hidden test after it with a
first check that tools/holdout's scorer applies the release's per-board rule sets (tools/holdout names no e9).

**Why:** the measuring cap was 10 of 20 (human-ordered e9); confirm + hidden test is program.md's only promotion
path, so I ruled it in but at the fewest Referee steps (2 added).
**How to apply:** a new confirm/hidden task, P0, with Step A riding on the in-progress Referee task's note; the next
router version (v26) waits for that job. Say in a [human] FYI when the month's last hidden run is spent.
Follow-up (PLAN c20261015-110817): "Step A rides on the in-progress task's note" FAILED: the Referee followed its
own handoff's Next (place run 1) from its in-progress task. Fix: set the ordered task in_progress yourself and put a
PAUSE note on the other in-progress task. And do the hidden-scorer check at the LAUNCH step, not at Step C: my read
found eval/holdout.py prepare() builds no e9 rule set (designer_of -> None), so a fix request can run beside the job.
Related: [[plan-finished-run-inside-live-job]].
