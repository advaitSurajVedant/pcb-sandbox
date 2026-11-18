---
name: plan-wrapper-deletes-arm-logs
description: Two-arm wrapper keeps only the picked arm's candidate_info and deletes the arms' work dirs, so an arm that drifts from its parent (v73 arm A karabas 14 v v71 10) can't be explained; spec arm logs kept from step 1
metadata:
  type: feedback
---
v73 (E565) runs v71 and v72 as arms and rmtree's the temp work dir; candidate.log's JSON is the picked arm's only. On t1 arm B repeated v72 exactly, arm A drifted from v71 both ways (karabas 14 v 10, Aleste 20 v 25) and no log said why. The pre-reg "arm A trails v71 -> load-bound, stop" fired on karabas but its premise was refuted by arm B under the same load -> overridden, job kept.

**Why:** a multi-arm wrapper is only judgeable per arm; the Referee's verdict needs each arm against its parent.
**How to apply:** any wrapper/portfolio spec must keep every arm's candidate_info and stdout in the output; a load-bound clause needs the control arm under the same load as its check. Read the per-arm JSON by matching arm_budget_s to boards (candidate.log path index 4 is the board, 3 is the set). See [[plan-early-arm-read-from-candidate-log]], [[plan-prereg-count-clause-premise-refuted]].
