---
name: plan-proximity-count-needs-base-rate
description: A proximity count passing its rule (E450 s1 36/37 near block wires) on a dense board needs a base-rate control; fold control into the next step's run, don't gate on it
metadata:
  type: feedback
---
E450 s1: block-first stage-1 nets within 0.9 mm of 36/37 via-cause spots (32 both layers), but 0/37 blocked by them alone. On a dense board that may be crowding.

**Why:** proximity rules pass easily on dense boards; E445 showed a denominator artifact the same way. Gating a directive's (D016) real run on the control would park it.

**How to apply:** spec the control (same count at spots the run DID close) as part (a) of the next step, launch the variant in the same step, and add a mechanism check (how many of the target opens close without a via) plus a stop rule. Pin any open builder choice (layer rule) in the bead. Related: [[plan-check-denominator-ours-any]].
