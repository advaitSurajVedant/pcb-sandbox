---
name: plan-fixed-wire-gate-cost-side
description: A gate "kept mm B >= 1.5x A" on locked (type fix) wires barely discriminates; gate on presence in final board + cost side (opens with same-job noise band, crossers open, DRC)
metadata:
  type: feedback
---
When a version locks plan wires (Freerouting type fix), "pair-mm B >= k x A" is almost sure to pass if the merge-back works, so it decides little (E477 s4, 11-09).
**Why:** locked wires can't be ripped; the real risk is the cost to crossers (E329/E312/E458) and wires lost between dsn and final (E465).
**How to apply:** gate on (1) count of fix wires present in the FINAL board, (2) opens B <= A + band from a same-job A-vs-A noise pair, (3) open crossers column, (4) no new DRC; state the honest pair-mm ceiling (plan's own, not designer's). If it passes, it is an oracle when "empty lane" was read from a past run: next needs a predictor. See [[plan-gate-passed-at-stage-but-later-stage-erases]].
