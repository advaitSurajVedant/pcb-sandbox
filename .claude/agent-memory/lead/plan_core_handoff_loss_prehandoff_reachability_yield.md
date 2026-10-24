---
name: plan-core-handoff-loss-prehandoff-reachability-yield
description: PLAN when our own core + Freerouting hand-off loses a champion-clean board by 1-few opens: read FR's first-pass unrouted count, spec a pre-hand-off free-path check that yields walling bundles (no extra FR time)
metadata:
  type: feedback
---
When the bundle core's hand-off loses a champion-clean board by a few opens (E059 s2, AVR-ZIF: 1 GND open), first read
fr-work/freerouting.log for the first pass's "N unrouted" (there 4; v40's later stages closed 3) and the open's nets.
Spec the fix BEFORE the hand-off: for each connection handed to Freerouting, a grid search past the core's copper; no path
→ yield the bundles a high-cost crossing path crosses (hand them over whole). Prefer it over a post-Freerouting rip-up
retry, which doubles FR time on a board already near the 600 s cap (AVR-ZIF total 523 s).

**Why:** deterministic, costs no Freerouting time, and the helper is reusable by the free-space experiment (E061, D001).
**How to apply:** spec = PART 0 diagnose (ribbons between the open's ends?), PART 1 the yield, then code step → gpu-run
launch step (paired with a CPU task of another experiment) → read step; same register rule as before. See
[[plan-launch-step-pairs-with-other-experiment]].
