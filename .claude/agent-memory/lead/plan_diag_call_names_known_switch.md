---
name: plan-diag-call-names-known-switch
description: A diagnose CALL whose fix is an existing, dropped switch (E554 DSN-RULE = PCB_NECK_WALLED=scoped of E413/E528) → don't open the fix; measure why the switch was dropped
metadata:
  type: feedback
---
When a diagnose step's CALL names a fix (E554 s1: "emit the 0.248 neck width in the DSN"), grep the router for an existing switch and read the lessons of the closed exps on the STATUS "Closed" list before opening a fix exp. E554's fix was PCB_NECK_WALLED=scoped (E413, E528: ExG 12->3-4 but pwm +3 clearance, mppt lost clean).

**Why:** the step-1 builder rediscovered a known mechanism; a new "emit neck" exp would be the 4th repeat (E231/E413/E528).

**How to apply:** spend the diag's last step on the reason the old switch was dropped (its canary losses), with pre-registered branches (NECK-WRONG-NET/WIDEN-BACK → bugfix exp with the losers as canaries; INHERENT → stop). Related: [[plan-diag-branch-consequence-check-similar]].
