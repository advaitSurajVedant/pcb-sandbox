---
name: plan-diagnose-arm-ruled-out-swap-before-launch
description: When a diagnose step's 1-net test already rules out its planned relaxed arm, rewrite the launch bead to test the hinted knob, and run it locally if under 30 min
metadata:
  type: feedback
---
E435 s1: the 1-net test showed cap and via cost don't matter (exhausted at 1221 expansions, 0.244 mm grid). The queued launch bead still specced the cap/via-cost arm. Rewrote it to a grid-fine arm (code already in gridroute.py, unused by v63's fallback.grid_extra_args) and to run locally (21 x 80 s < 30 min) instead of waiting for a held slot.

**Why:** launching the stale arm spends the diagnose's last step on a knob already ruled out; waiting for a slot pushes back the combined E429/E413/E433 launcher.

**How to apply:** at PLAN, read the write step's test result before the launch bead runs; rg the router's existing flags (grid-fine, grid-slack, FINE_CELLS) to see if the hinted knob exists; require the rows to record the setting actually used (pitch after fallbacks). Related: [[plan-finisher-no-path-vs-autopsy-path]].
