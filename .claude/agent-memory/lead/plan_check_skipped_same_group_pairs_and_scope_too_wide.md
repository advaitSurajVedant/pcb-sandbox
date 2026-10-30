---
name: plan-check-skipped-same-group-pairs-and-scope-too-wide
description: Two "the X isn't the problem" conclusions were void because the check/scope was narrower or wider than claimed (E246 legal plan skipped same-bus pairs; E245 finisher handed FR 574 conns not 165)
metadata:
  type: feedback
---
A "legal plan" (E246, 152 -> 0 clashes) was only legal between different buses: plan_conflicts skipped same-bus pairs (`ga == gb`) and ignored pads and drill holes; E247's literal lay found 14 same-bus lane pairs within 0.025 mm and 8 hole hits (DE 7/44). Same day, E245's Aleste finisher "with its time share" kept 0 because Freerouting got ~574 unrouted connections (whole via nets stripped), not the 165 opens.

**Why:** a check's name ("legal", "only the via opens") was trusted without counting what it covered; both experiments drew a wrong "this part is fine" lesson for a cycle.

**How to apply:** when a spec says a check passed or a scope is limited, ask for the count of what it covered (pair kinds checked, connections handed over) in the same step, as a first gate before the main measurement (E248, E249 checks do this).
