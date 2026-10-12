---
name: plan-no-ready-builder-task-join-stored-tables
description: PLAN with no ready builder task after a block ended and a new suite released - join the builder's stored tables on the suite's ids, find a voided part of an older measure bead, dry-run its input guard
metadata:
  type: feedback
---

When the builder has no ready task and a new suite was just released, do the join of stored tables myself before ordering anything (c20261012-012935, about $2.7 in all): suite ids x the builder's per-board tables -> clusters.tsv with each cluster's share of the room left (sum of (1 - T2) over its boards / n boards). A pure join is lead arithmetic, never a builder step.

**Why:** the join named the cluster in two script runs (place-v2: 20 of 35 never clean with placement-v4, 16 ROUTER-BOUND = .079 of .084) and showed that an older measure bead (pcb-0rb6) had a part B, void in that bead, whose script option, rows (conn.tsv, column part) and input files were all waiting. A new script would have repeated the turn-cap cut of that bead's first step.

**How to apply:**
- Look for a voided part first: `bd show <measure bead> | rg -i 'void|part B'`, then `rg -n "part|argv" scripts/<its script>`.
- Dry-run the new spec's guard at the PLAN (inputs.py: the files the script's path function returns, per board) and state the count in the spec; count the rule's largest possible reach so the word can settle (see [[review_routed_trial_and_reach_count]]).
- Two tables can disagree on `connections` (LED_port-status 136 against 40): name in the spec which file's count the reach divides by.
- A word like ROUTER-BOUND (reference leaves 1 or more open) hides a placement share: print open counts of both placements beside it (1 against 45).
- A release can remove a reason of an older departure ("pool boards are not placement-suite boards"): rg the ledger for the decision and say so in History, without acting on builder numbers.
- Bash forms refused here: `for` loops, `$var`, awk with braces, `echo ==` (zsh). Write a .py by Write at the first refusal, not the third.
- The grid-run recorder holds the load rule in its report text: a rule change is a scoreboard edit; a stop rule ("a LOADED wave ends the run") needs none. See [[plan_documented_fetch_and_one_item_referee_step]].
