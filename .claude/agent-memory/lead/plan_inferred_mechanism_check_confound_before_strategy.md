---
name: plan-inferred-mechanism-check-confound-before-strategy
description: Diag gave an inferred cause ("likely the via pass", E489) right before a strategy step → 1-step no-job confound check (arm settings diff) so strategy doesn't anchor on it (E490)
metadata:
  type: feedback
---
When a diagnose's call is a guess ("likely X", E489: Aleste gain "likely the via pass, +170 vias") and a strategy step is queued, don't harden the guess in the lesson; spend the idle builder step on a 1-step no-job check: first diff the arms' settings/launcher branches (a confound voids the gain), then measure the mechanism.

**Why:** strategy steps anchor on the latest lesson; an unmeasured mechanism or a setting confound between arms would steer the main bet wrongly. Also the diag slot is free (doesn't count against 3) so the builder needn't idle.

**How to apply:** also check the brief's WHERE IT FAILS lineage (was v40 280 opens; v65 had 46 opens/7 boards, 2 inside designer bundles) and state the lineage in STATUS/handoff for the strategy step. See [[plan-main-bet-ended-diag-before-strategy]], [[plan-brief-autopsy-pinned-old-run]].
