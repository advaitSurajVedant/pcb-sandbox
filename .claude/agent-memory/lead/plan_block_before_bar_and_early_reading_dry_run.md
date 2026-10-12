---
name: plan-block-before-bar-and-early-reading-dry-run
description: PLAN with nothing changed where the only builder work was a line block I had tied to a bar 3 Referee steps away; opening it as a stated departure with a no-version trial step; the Freerouting log's per-pass time series; a dry run that checks a rule is defined without reading its outcome
metadata:
  type: feedback
---

A condition I fixed myself ("the block starts once the suite has a bar") is not a reason to leave the builder
without a step: if the block's first step produces no version and needs no bar, open the block and write the
departure with its reason in STATUS Next and the ledger's History line.

**Why:** PLAN c20261011-224350 (after PLACEMENT-EFFECT; place-v2 in eval/ but no RELEASES line, bar at least 3
Referee steps away at one 35-board run per step). A routed trial of a new search candidate is line work by the
pcb-xbj1 precedent (it counts when it ends), unlike a confirm of an existing version's pick ([measure], no line).
The version step can wait for the bar; the trial cannot be judged by it anyway.

**How to apply:**
- Candidate for a trial: `bd show <the task that tried the knob> | rg -i 'close|reason|<flag>'` first. pcb-bsz's
  close reason said margin 4 won 6 boards and hurt 2, so the axis is per board: one candidate (margin 8) with a
  fresh control, 2 + 2 routes, the pcb-uzgx form (28 routes, 8 waves, 28 min). Two candidates with fresh controls
  are 14 waves and do not fit a step.
- A no-routing time series exists: `<route wd>/fr-work/freerouting.log` has one "Auto-routing stage started" line
  and per pass "pass #N ... (U unrouted and V violations)" with time stamps; router.log has fr_final.unrouted and
  total_s. On the 7 confirmed boards the last pass ended between 1.1 s and 203 s: open is not the same as
  time-bound, the rest of total_s goes to later stages.
- Dry run of a rule I order (look.py): count logs, start lines, passes, where the reading is undefined, missing
  keys. Do NOT compute the agreement or the word: that is the builder's measure, and the handoff says "not read".
- pcb-uzgx's r1 and r2 were in different waves (the load column pairs S1 with I1): the 1-in-6 chance of HOLDS
  assumes that; ask the REVIEW to check it on the new table.
- Bash: a `for f in ...; do ... $f` loop is refused ("Contains simple_expansion"); list the commands one by one.
- Next had 16 lines: the answered question and reply lines (6 hours old, 3.5 KB) went verbatim to the Risks
  archive by apply.py with a pointer sentence; STATUS fell to 56,457 bytes. pcb moves only the From-the-human
  section, never inline answered lines.
- Cost: $2.2 of $4, 24 calls; the spec checks ($0.5) were the largest part after the mandatory reads.

Related: [[plan-fresh-route-confirm-and-risks-cut]], [[review-apply-step-and-confirm-word]],
[[plan-issue-branch-time-left-check]].
