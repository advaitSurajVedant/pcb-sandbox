---
name: plan-diagnose-no-majority-cap-full-extend-for-plain-baseline
description: Diagnose ends with no reason at 50% and the learn exp it would open can't fit (cap 3 full) → extend the diagnose once to measure the plain baseline the learn check needs
metadata:
  type: feedback
---
E123's walk (10-25) split 125 misses: via spot 51, box 35, grid 21, plan 15; pre-rule ">=50% → learn exp" not met, and E108 (owner-blocked scoring), E121 (main) and E124 (D003's only carrier, unstarted, already parked once as E117) filled the cap.
Did: `exp budget E123 --add 2 --why` and one last measuring step = the plain baseline (offer every free via spot, box x2, designer via rank under plain rules), with a pre-ruled split (>=60% at <=5x pops → core fix; else learn exp takes E124's slot). Compare walk reasons against the control set too (via spot 7% of found paths vs 41% of misses; box 1% vs 28%; grid 12% vs 17%, not telling).
**Why:** stopping E124 again would park D003 twice; stopping E108 orphans D011; the plain baseline is what the learn exp's check needs anyway, so D006/D009 keep moving.
**How to apply:** when a diagnose's top reason has no majority and slots are full, don't open or stop to make room — extend the diagnose once for the baseline arm that decides plain-fix vs learned-model, and name the slot the follow-up takes.
