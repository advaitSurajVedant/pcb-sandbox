---
name: plan-fr-violation-count-is-static
description: Freerouting's log "N violations" is constant from pass 1 (srambo 96 = its mask bridges, Aleste 178), not a mid-pass-cut signal; use the eval classifier overlap count
metadata:
  type: feedback
---
FR's per-pass "violations" number is static from pass 1 (srambo 96 = solder_mask_bridge 96; Aleste 178 through pass 8), so it can't show leftovers of a clock cut. I put "178 own violations at the cut" in E558's target; the builder (E558 s2) flagged it.
**Why:** a premise built on that number is wrong from the start.
**How to apply:** for illegal router copper, use eval.drc classifier counts (through-pad overlaps, conflicts) or kicad-cli breaks, never FR's log count. See [[plan-fr-violations-check-clock-cut-and-control]].
