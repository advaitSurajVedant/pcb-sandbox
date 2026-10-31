---
name: plan-ratio-stop-line-confounded-by-completion
description: Kept-mm ratio stop line passed on paper (E270 ALONE 1.46x) but all from one board routing more nets; kept share of routed length was flat/lower everywhere → stop lines need kept/(kept+diverged) too
metadata:
  type: feedback
---
A kept-mm ratio stop line (E270 ALONE vs v40: 4392 vs 3016 of 8436 designer mm = 1.46x, line 1.2x) passed only because Aleste routed more bundle nets (open 19 vs 42). Kept share of routed bundle length, kept/(kept+diverged), was flat or lower on all 4 boards (Aleste 37.5 vs 36.7%, karabas 19 vs 21%, srambo 47 vs 53%, Control 35 vs 38%); without Aleste 0.89x. I stopped it on the hypothesis, not the paper pass.

**Why:** absolute kept mm grows with completion; it can't separate "kept together better" from "routed more of the bundle".

**How to apply:** every bundle stop line names both kept mm AND kept share of routed length (or holds open bundle nets equal), plus the number without the biggest board. Related: [[plan-stop-line-one-denominator]], [[plan-parting-taken-bus-first-alone-test]].
