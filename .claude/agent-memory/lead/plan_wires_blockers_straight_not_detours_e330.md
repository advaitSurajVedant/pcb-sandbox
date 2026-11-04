---
name: plan-wires-blockers-straight-not-detours-e330
description: E330 (11-03) showed that wires-cause blockers on P8000 and karabas-nano are straight (92%/72% within 1.1x of the designer's length), so don't spec "shorten the blockers"; the gap is lane and layer
metadata:
  type: project
---
The wires that block the wires-cause opens on P8000 (14) and karabas-nano (19) are straight, not detours. P8000: 25 blocking nets, 92% within 1.1x of the designer's length for the same net. karabas-nano: 72% within 1.1x. The designer runs the blocked net on the other layer in 32 of 71 and 44 of 112 open/blocker pairs.

**Why:** routing order, rip-up and re-lay had already failed on these boards, and so had the designer's via spots on karabas (E207) and a direction cost (E205). Shortening was the last idea based on length, and the data rules it out.

**How to apply:** for the wires cause on these boards, plan which layer and lane each net takes (the bundle core's job, or a layers-lever test on P8000, which has never had one). Gate it on E328's answer, which says whether a quarter-length run is a cheap screen. A diagnose with budget 1 that records its result as a second step shows as over budget, so settle it with `exp stop` at the next PLAN. See [[plan-fixed-bundle-ceiling-per-board]].
