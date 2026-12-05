---
name: plan-fresh-board-zero-vias-both-arms-export
description: A board with opens and 0 vias where both pick arms end alike is an export fault, not a new cause class; D012 fixing half = lone vias on single nets (E576), check offline
metadata:
  type: project
---

One-board anomaly on a fresh set (E573 epapercard: 2 layers, 0 vias, B.Cu empty, 20 of 38 opens) → before ruling NEW-CAUSE, read the e565 arm line (both arms 21/20 opens, same 69 errors = fault before the pick) and scan autopsy `vias` ours v designer over the newest runs for siblings (none). Ruled ONE-BOARD, 1-step diag (E577), no scored-set RFC.

**Why:** the builder's handoff left "arm not read" and "cause unknown"; both were one tool call in the stored stdout JSON. A bundle score on a 0-open board from one 4-wire bundle (ExG-type 0.297) went to the owner as "30%" and had to be withdrawn.

**How to apply:** per-board bundle score to the owner only with bundle count and mm. Via-count fixes (lowest tier) are checked before v after on the same routed boards, not by a Referee rerun (drowns in the opens band); tell the owner they don't raise clean counts. `exp similar` on "needless vias" finds nothing: E576 is the first after-routing via removal. See [[plan_ceiling_table_gains_only_and_repeat]].
