---
name: plan-human-reopen-new-approach-as-new-line
description: PLAN when the human answers "reopen X work with a new approach, not tuning": open a NEW line (fresh counts, best = parked line's best) and make step 1 a stored-log lever check before the build
metadata:
  type: feedback
---
Human answer (a) 2026-10-17 07:16 "reopen router work aimed only at large boards, new approach, not more tuning" ->
new line fr-regions (not fr-keepout reopened: its window was frozen mid-count), ACTIVE, counts 0, best = v34; a gain
can be "1 more large board". 3 beads chained by `bd dep add <later> --depends-on <earlier>`: step 1 (PART 1 stored-log
read decides the lever, with an explicit park-at-once clause; PART 2 opt-in build + one-board smoke), step 2 (fast
loop as one job, OFF = Referee's stored runs), Referee screen only if registered.
**Why:** a fresh agent needs the lever's evidence before a multi-step build; the stored logs answer it for free.
**How to apply:** Freerouting's per-pass counts are in runs/eval/<cand>@<v>-e9-rN/dev-v2-rs/<board>/s0/fr-work/
freerouting.log ("pass #N ... (U unrouted ...)"); candidate.log line 1 = candidate_info JSON ("threads": 1 in v34).
Write analysis/edit scripts as files (python heredocs with braces+quotes are blocked); use bd --body-file for specs.
See [[plan-human-redirect-start-queued-line-park-active]], [[plan-test-lever-inertness-before-building]].
