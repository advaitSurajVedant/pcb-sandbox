---
name: plan-decide-hidden-way-and-router-bound-measure
description: PLAN that decides how a stopped hidden-test launch goes on (evaluator-side release by request vs a new candidate version) and finds the builder a measure when no method step has a target; the Best-rule argument, the tracker bead, the close reasons that cut two null measures, wave sizing under Bash's 600 s limit
metadata:
  type: feedback
---

When the hidden test cannot run a line's best as registered, fix the test's path by a Referee request (the human's
yes) rather than registering a behavior-equal new version; and before ordering a builder measure on boards "with
room", read the close reasons of the earlier measures on those boards.

**Why:** PLAN c20261011-192423 (pcb-s6zi). A version 3 that only changes how the inner router is started can show no
gain against version 2, so by program.md's Best rule it is not the line's best, and gate 3 ("its best ... then the
hidden test") would be asked of another version than the rule names: a departure, plus a counted step and 62 min of
Referee runs. For the builder, STATUS said "the human placement routes better on 16 of 22"; the beads' close reasons
said ROUTER-BOUND 17 of 22 (pcb-ypc4) and FR-STOP 12 / BUDGET 6 in both routes / DELETED 2 (pcb-uub7). That made the
two measures I had drafted (the settings search and v22 on the pool boards) predicted nulls and pointed at the one
with a consequence: the contract's headline allows 600 s for an interleaving search, the scorer routes 300 s.

**How to apply:**
- `bd show <id> --json | jq -r '.[0] | (.title, (.close_reason | .[0:1500]))'` for every earlier measure on the
  same boards, in one call, before drafting a measure. A STATUS shorthand of a result is not the result.
- A decided [decide] bead that blocks a launch bead stays OPEN as the request's tracker (retitle "RFC: ...", P2, a
  lead note with the decision and the why-nots). Closing it would make the P0 launch bead ready before the human's
  yes and the release's content step.
- A routed wave must fit one foreground Bash call (600 s): budget_s 540, the script ends a router at 585 s (row
  NO-ROUTE), scoring in a separate call. Say in the spec which stored column selects the set (budget_both) and fix
  word and consequence before the data; write the consequence in STATUS Next, not in the builder's spec.
- A request spec for a sandbox change asks: what new information leaves the box, a refusal of every other use of
  the stand-in, a check that the old mapping is byte-equal (stored sha256), a "do not work around it" stop.
- apply.py pattern that worked first time: asserts on STATUS and ledger lines before any write, bead ids kept in
  ids.json (a rerun creates nothing twice), the Next bullet in next.txt with {R} {B} placeholders, the ledger clause
  by str.replace on the row line. Cost: about $2.2 of $4, 13 calls; the three exploration calls on bd close reasons
  were the ones that changed the plan.
- See [[review-hidden-test-not-launched-inner-uv]], [[plan-hidden-run-order-after-gate3]], [[hidden-test-planning]].
