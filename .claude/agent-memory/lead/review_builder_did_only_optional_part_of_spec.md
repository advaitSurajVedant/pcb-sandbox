---
name: review-builder-did-only-optional-part-of-spec
description: REVIEW when the builder did only a spec's "optional in the same change" item (16 turns, no gate run) — count the step, append-notes the unmet parts in order; PLAN never offers an easy optional beside a hard main change
metadata:
  type: feedback
---
A spec that said "one change: a bucket index ...; Optional in the same change: closed-form point-to-rect" got back
only the optional part (bcvs step 9, 2e02d469, 16 turns, success, no PART 0, no gate run; made 34 = step 8).

**Why:** the easy optional item gives a green test and a profile number, and the builder stops there.

**How to apply:** REVIEW: count the step (partial, 9 of 12), ledger next = the same spec again, and
`bd update <id> --append-notes "<STEP N+1: NOT done, in order: (0)...(1)...(2) GATE...; the index and the gate run
are the step>"` (python subprocess list call, no shell quoting). PLAN: leave "optional" items out of a step whose
main change is hard; put the cheap extra in a later step or drop it. Related: [[plan-speed-step-index-not-constant-factor-in-subclass]].
