---
name: plan-fr-zero-vias-on-via-class
description: E428 s4 found Freerouting lays 0 vias on via-class 2-pin nets (120-ch, also v63); grid fallback lays them → diagnose E431 rules-vs-room before more via work
metadata:
  type: project
---
A stage diagnosis inside a core exp (E428 s4) showed the biggest cause (via, 136/280 opens) may be a wrapper/DSN
rules issue: Freerouting stops by its own stagnation rule and never vias the 2-pin header-to-cap nets; only the
grid fallback (stage 06) routes them, in v63 too. E093 had said Aleste loses by time, not rules.
**Why:** a side finding from a diagnose can name a cause shared by the champion; split it into its own off-cap
diagnose (budget 1, no job, lone-net FR run on an empty clipped DSN) instead of folding it into the core exp's budget.
**How to apply:** at the next PLAN read runs/builder/e431/diag.md: rules bug → --bugfix exp (FR frozen otherwise);
no room → E428 hands via nets to the fallback with v63's time share.
