---
name: plan-autopsy-path-optimistic-real-rule-negotiate
description: E265 (10-31) autopsy "free/via path" mostly illegal at the board's real rule (6/45 legal alone, 29/30 autopsy-gap paths fail DRC) → treat free/via counts as upper bounds; next lever = make room jointly (negotiated window E267), not looser search
metadata:
  type: project
---
Autopsy "a path existed" / "via that fits" counts are optimistic: it searches at 0.15 mm, not the board's own gap.
E265 s1: of 45 no-path opens after own-finisher v1, re-searched with one setting changed at a time and checked
alone by KiCad DRC, 6 legal (half pitch 5 on Aleste, autopsy gap 1); autopsy gap found 30, 29 failed DRC
(clearance 268, mask bridge 189). All 18 batch rejects were illegal alone too.

**Why:** plans built on "free" counts sent 2 experiments (E262, E265) at opens that need room made, not search.
The fix (autopsy reads board clearance) was approved 10-28 but only the human can apply it (tools/).

**How to apply:** until it is applied, read free+via as upper bounds; spec "checked alone at the real rule" in any
finisher step. Sequential rip-up/re-lay failed 6x (E132/E134/E137/E139/E192/E259: 17/51 laid, 16 lost a lifted
net), so E267 tests negotiated congestion (all lifted nets together, rising shared-cell price) on half pitch.
Related: [[plan-finisher-grid-stricter-than-autopsy]], [[plan-walled-are-power-pins-local-zone]].
