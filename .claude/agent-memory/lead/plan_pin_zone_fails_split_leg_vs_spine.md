---
name: plan-pin-zone-fails-split-leg-vs-spine
description: E240 whole-ribbon check NO-GO (12/44) because violations sat in the pin-to-ribbon leg, not the spine; next exp splits leg vs spine with a designer-leg arm (E241)
metadata:
  type: project
---
E239 (14/44) and E240 (12/44) on P8000's PA region both failed in the pin zone: ban/retry on spine cells left bus 0 at 119 violations (89 just below the pin row); a 2.5 mm pad row past the pins blocks any straight taper. Designer paths lay 39/44.
**Why:** three core exps in a row tuned the spine search while the failing part was the pin leg; the check never isolated it.
**How to apply:** when a planner's own arm fails and the designer arm passes, add a half-designer arm (designer legs + own spine, or the reverse) in the same step so the NO-GO names the half. Spec arm S re-run first when the builder left code in an experimental state. See [[plan-designer-arm-passes-own-plan-fails-new-planner-exp]].
