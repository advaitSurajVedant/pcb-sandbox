---
name: plan-brief-autopsy-older-run-check-summary
description: Brief's WHERE IT FAILS showed v40-e14 (280 open, via 136) while autopsy summary's newest was v57 run 2 (101 open, wires 44 largest); short exp similar missed E245/E249 that exp new then listed
metadata:
  type: feedback
---
At PLAN, the brief's WHERE IT FAILS can lag the newest autopsy: 11-04 it showed fr-keepout@v40-e14-c2 (280 open: via
136) while `tools/autopsy.py summary` already had v57 run 2 (101 open: free 8, via 35, wires 44, walled 14). The cause
ranking flipped (wires became largest), so targets built from the brief would be stale.
Also: `exp similar` with a short paraphrase found only E242 (0.46); `exp new` with the full text then listed E245 (0.58)
and E249 (0.62), two Aleste via-spot finishers at the extremes (wide unlock drowned FR: 574 unrouted; lock-all moved
nothing: 0/84). E339 (window unlock) is the middle, so it stood, but the spec had to cite them after creation.

**Why:** a target from a stale run or a missed past try wastes a builder step.

**How to apply:** run autopsy summary before writing any --target; run `exp similar` with the full hypothesis text
(not a short phrase) and read every hit >= 0.5 before `exp new`. Related: [[plan-bar-stale-after-champion-setting-change]].
