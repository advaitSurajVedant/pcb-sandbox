---
name: plan-concentration-rule-topk-bias-then-causal-hybrid
description: A "top-k parts carry X% of opens" rule is biased up by the pick; rule per board against a random-draw null, then test cause with a hybrid layout before any placer change
metadata:
  type: feedback
---
A concentration rule that picks the top-k parts by count and compares their share with their connection share fires by chance (E583: raw excess 28/44/8 points, against a random-draw null 15/25/-7). Rule per board on the null-corrected number, name the mechanism (bobc: 5 parts 180 deg off the designer; ExG: U1 11 mm off), and stop the diag with that.

**Why:** paired whole-layout comparisons are correlational; a placer bet built on them can aim at a property most parts share (the rotation base rate was never counted).

**How to apply:** the next step is a causal diag, not a placer experiment: change only the named parts in our layout, add a control that re-places with the part pinned at our own pose, P0 on each arm, base rate over all parts in the same bead, numeric branches pre-set from same-layout spread (E584). Short hybrid routes go before a 6 h Referee confirm: reopen and defer the confirm bead (ISO Z). Global spacing is closed by E580 placediff (gaps equal ours v designer).
