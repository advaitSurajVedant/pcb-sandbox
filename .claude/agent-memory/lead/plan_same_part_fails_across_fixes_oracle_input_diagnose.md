---
name: plan-same-part-fails-across-fixes-oracle-input-diagnose
description: When 3+ fix experiments in a row lose at the same part (E091/E104/E130/E131 all lost pad-to-ribbon stubs), stop fixing and open a 1-step diagnose that feeds the designer's own version of that part (oracle input) to decide fix-the-part vs change-the-plan
metadata:
  type: feedback
---
When the builder's dump shows the same counter failing across several fix experiments (E131: stub_fail_tail 95; E091: 102 tail stubs; E104: 34 stub_blocked), the next step is not a 5th variant of the builder's own idea (offset lane, fewer vias) but a diagnose (budget 1, not counted in the cap) that gives the core the designer's copper for exactly that part (E133: designer's pad escapes on 120-channel), with pre-ruled bars both ways (>= bar: our maker is the part; well under: the plan around it is wrong, move board or cause).

**Why:** REPEAT WATCH said core 17 in a row without gain and D005 says stop repeating; an oracle input separates "no room" from "our maker misses room" in one step.

**How to apply:** grep the builder's stats JSON line (run log) for the drop counters before ruling; carry the main-bet directives on the diagnose (directive read --exp); last step went to the main bet → the waiting learn task gets p0 first. Related: [[plan-our-piece-fails-where-designer-copper-proves-room-replay-diagnose]].
