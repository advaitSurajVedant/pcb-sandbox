---
name: plan-middle-core-result-extend-local-widen
description: E298 lane rollback landed between go and stop lines (srambo unc 27->6, bundle .30 > .232); extend once with a local widening, same lines; ls builder-claimed files at PLAN
metadata:
  type: feedback
---
A core result between the go and stop lines that beats the baseline on the target metric (E298: rolling back only
the unjoined lanes and re-routing their nets closed 21 of 27; bundle score .30 vs lanes-off .232; DRC equal) gets one
extension of +2 with a local widening of the same idea (round 2 also rolls back each open lane's bus neighbours),
same lines, keep-only-if-better guard.
**Why:** core had 62 tries without gain; a middle result with a real metric gain is the best lead, and a new
experiment would reset context for no reason.
**How to apply:** at PLAN, if budget is used and the result is MIDDLE with the target metric up, `exp budget --add 2`
with the numbers in --why; spec the read file path and require "check it exists" (E298's read.md was claimed in the
handoff but never written). Related: [[plan-stop-line-unequal-pipelines]], [[plan-join-spec-simplified-check-impl-before-stop]].
Outcome 10-31 18:37: the widening round went 6->4 (still MIDDLE, line 3) at budget 5/5, already extended once -> stopped with the lesson naming the blockers (joined lanes of the same buses + GND) and opened E299: next escalation (whole bus + blocker nets out, keep-if-better) AND a second board in the same job, so a GO also tests generality.
