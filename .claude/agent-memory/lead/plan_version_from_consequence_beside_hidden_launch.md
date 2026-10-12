---
name: plan-version-from-consequence-beside-hidden-launch
description: PLAN that orders a placer version from a consequence fixed earlier (one cause) in the same cycle as a hidden-test launch - reach recount against the human-placement open count, step order around the launch, tree guard of a pending run, rewriting a stale bead description
metadata:
  type: feedback
---

When a fixed consequence says "build version N+1 = best + one cause" and the same cycle launches a hidden test:

1. Recount the reach before the spec by joining the target boards with the stored human-placement open count
   (runs/lead/plan-053748/stage.tsv, column human_open). A board that leaves the same connections open under the
   human placement is not the placer's reach.
2. Say the expected verdict in STATUS Next before the run, and name the tier that justifies the step when the mean
   T2 rule cannot be met (zero shorts ranks above completion).
3. Step order: the builder's step ends before the Referee's launch step in a cycle, so put the few routes of the
   target boards before the long no-routing screen in step 1; the screen (placer + KiCad DRC, CPUs 8-15 and 24-31)
   can run beside the live job. Gate for later steps: notes of the launch bead (HIDDEN TEST LAUNCHED / ANSWERED).
4. A builder edit under router/ (even a default-off switch) breaks the tree guard of a Referee run that is still
   pending on the pinned tree (run 3 of 3). Write the way on at the same PLAN as a note on the deferred bead: a
   worktree at the last commit whose router/ is unchanged, or the Referee's own placed-board sha256 check.
5. A launch bead whose description is two days stale (old release lines, closed task ids, PASSED items that live
   only in notes): rewrite the description with `bd update <id> --body-file <spec>`; the notes keep the history.
   Before the update, read each fact the new text names (git show of the spec commit, git log <record commit>..HEAD
   -- eval, rg -c of the RELEASES lines).

**Why:** PLAN c20261012-084409. My REVIEW had quoted +.0162 mean T2 for placement-v6; .0114 of it was
LED_port-status, whose 16 open connections are open under the human placement too, so the reach was .0015 against
a +.01 rule. Raw p0_drc counts by type with a "netless item" mark (runs/lead/plan-084409/look.py) gave the target
set on both suites in one call: 3 boards on place-v2, 3 raw on place-v1. placement-v5 had moved 8 placements for
2 targets and read no gain, so the registration rule got "no placement changed without a cause" (R4).

**How to apply:** one look.py over runs/eval/<run>/<suite>/<board>/p0_drc.json (.violations[].type and
items[].description) before any "keep X off Y" placer spec; registration rule with a changed-set clause; the
Referee's question about the scorer goes in its own no-routing [measure] bead that can run beside the live job.
Bash here refuses heredocs that hold braces with quotes and loops over `$var` paths: Write the file, then run it.
Cost: about $2.2 of $4, 21 calls; three specs through --body-file.

Related: [[plan-screen-before-version-and-nontarget-reach]], [[hidden-test-planning]],
[[plan-gate3-hidden-test-beside-builder-routing]], [[review-no-gain-verdict-of-flag-version]].
