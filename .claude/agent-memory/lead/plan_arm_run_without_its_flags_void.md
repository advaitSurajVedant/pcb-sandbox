---
name: plan-arm-run-without-its-flags-void
description: E225 s1 arm A ran bundle_after without --room/--fr-s, so the crossing price, cut cap and FR clean-up were off; NO-GO was void. Check the run command's flags against the spec before reading the verdict.
metadata:
  type: feedback
---
A NO-GO arm can be void because the builder's job script left out the flags that make it the arm the spec named.
E225 s1: scripts/e225_job.py ran router/bundle_after.py with only `--cross-cost 6 --max-cut 8`; both act only under `--room`,
and the Freerouting clean-up runs only with `--fr-s` (default 0). Tell-tale: opens_after_core == opens_after in 41/41 rows
(no repair ever ran), 2 of 41 bundles kept.

**Why:** the lead nearly gated the learning exp (E226) on the void 5% share kept and would have stopped it.

**How to apply:** before accepting an arm's NO-GO, rg the job script's command line against the tool's argv parsing
(which flags are inert without another), and look for a "before repair == after repair" column. Spec the full flag
list in the bead ("--room --cross-cost 6 --max-cut 8 --fr-s 60"), not "E223's settings". Same family as
[[plan-run-both-champion-arm-not-champion-run-first]].
Same for Referee scores: a version switched on by env vars (E231 neck-walled-v1 needs PCB_NECK_WALLED=1 AND PCB_E190=1,
only in the builder's handoff) → copy every switch into the referee bead notes the PLAN the version is registered,
and check the referee spec carries them before reading its verdict (missing = plain v40 run, void).
