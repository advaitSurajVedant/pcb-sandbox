---
name: plan-check-denominator-ours-any
description: E445 "ours below chance" (18%/0%) was a denominator artifact; conditioned on our plan reaching the part it was 36% (near chance) → read the "any" count before writing a lesson
metadata:
  type: feedback
---
Before writing a "below chance" or "anti-correlated" lesson, check the conditional denominator in the rows (E445: ours 51/280 looked below chance, but ours_any 143/280 → 51/143 = 36% vs chance 29%; karabas 0/33 = plan never reaches those parts).

**Why:** the headline number mixed "picked another gap" with "never went there"; the real finding was a corridor miss, not a picker bias, and chasing a picker would have wasted cycles.

**How to apply:** for any hit-rate diagnose, ask "of the cases where we were there at all"; spec the next diagnose to split the misses by where we went instead (E446). Related: [[plan-local-hop-fails-block-is-ribbon-path]].
