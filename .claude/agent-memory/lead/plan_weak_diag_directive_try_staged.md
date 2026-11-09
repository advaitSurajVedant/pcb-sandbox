---
name: plan-weak-diag-directive-try-staged
description: PLAN rule - a directive's diagnose came back weak (E479 order: 42% / 62% ~ chance) → still try it small; order only reaches Freerouting via staging; fr-wrapper lever is refused as frozen
metadata:
  type: feedback
---
When a diagnose for an owner directive fails its bar (E479: blockers longer 42%, other angle group 62% vs 75% chance),
stop the diagnose but open a small (budget 3) version anyway with a same-job plain control: the directive says let the
evidence decide, and only a run is evidence.
**Why:** constitution: never park or narrow a directive; a bad idea gets a small budget, not a skip.
**How to apply:** Freerouting ignores DSN net order (pcb-foii 10-17), so any routing-order idea runs as `--fr-staged`
(stage 1 = chosen nets, fixed; stage 2 = rest; examples router/e286_launch.py, router/e319_job.py). `lab.py exp new
--lever fr-wrapper` is refused as frozen settings; staging by a net grouping fits `--lever group` (E482).
