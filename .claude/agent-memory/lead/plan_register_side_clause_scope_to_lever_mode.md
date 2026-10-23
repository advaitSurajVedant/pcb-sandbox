---
name: plan-register-side-clause-scope-to-lever-mode
description: PLAN pre-rules for registering a narrow lever - side clauses like "no counted X in any fresh row" must skip rows lost to another known failure mode
metadata:
  type: feedback
---
A register rule's side clause ("no fresh row with a counted track_dangling") vetoes on ANY row, so a row already
lost to a different, known mode (the router's own open before any clean-up) blocks the lever's version.
pcb-fvf0 (10-22): trim cleaned v44 r1 offline, Hort h2 clean, but h1 had the router's own open + 3 stubs ->
R2 failed -> R3, no v45, one window step spent.

**Why:** the loss modes on a flipper board are several (Hort: clean-up cut vs fallback open); a clause written
for one mode reads the other mode's debris as the lever's failure.
**How to apply:** when pre-ruling, scope each side clause to rows the lever could act on (e.g. "rows whose router
end count is 0"), and state what a row lost to the other mode means (counts as unclean, not as a veto). Never
re-rule after the read; fix it in the next bead.
