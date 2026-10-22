---
name: review-compressed-block-keeps-next-step-on-line
description: REVIEW when a builder did a 2-step block's both parts in ONE builder step: the block still owes a step; next builder step stays on that line
metadata:
  type: feedback
---
When the builder finishes a line's planned 2-step block in one builder step (ldt0 data steps 1-2, 2b2fb872, 2026-10-21),
count 1 builder step on the line, not 2, and keep the next builder step on the same line (program.md Shares: blocks of
2 or more consecutive builder steps), shifting the other line's steps by one.
**Why:** the protected budget and block rule count builder steps, not the spec's step numbers; switching lines early
breaks the block-of-2 rule and wastes the exploring share.
**How to apply:** at REVIEW, rewrite both ledger rows' next cells (whose builder step is which), leave the task deferred
with a bead note "PLAN specs step N and sets it in_progress"; don't undefer the other line's task yet.
Same when the builder CLOSES a block "no lever" at step 1 (pcb-w82s, placement, 2026-10-21 c223957): check the park
clause's own condition against its table (there: "no cluster of 2+" vs a 7-board cluster) — the builder's "no existing
switch fits" is not the clause. Not met → line stays open, step 2 = a stored-file premise check of the builder's own
candidate lever, with a re-park clause; spec it in STATUS Next for PLAN.
Related: [[review-poll-only-builder-step-counts-on-line]].
