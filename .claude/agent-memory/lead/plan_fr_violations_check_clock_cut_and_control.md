---
name: plan-fr-violations-check-clock-cut-and-control
description: When FR's own copper is illegal after export checks pass, check freerouting.log for "completed with timeout" (mid-pass cut) and use an uncut board as control before any fix (E557->E558)
metadata:
  type: feedback
---
E557 NONE: Aleste's 112 breaks were FR's own copper; FR was cut by job_timeout mid-pass 8 (pass 8 686 s v pass 7 1153 s) with 178 violations. Only Aleste hits the FR clock in v71 t1; srambo has 96 fr_final violations with no cut (legalize del 0).
**Why:** a "timeout leaves transient illegal copper" story looked obvious but srambo's uncut violations could refute it for free.
**How to apply:** rg "stage completed with timeout" in fr-work/freerouting.log across boards; compare fr_final violations + legalize history of an uncut board offline before spending an FR run (-mp N that ends before the clock). Related: [[plan-fr-saves-only-at-end-static-split]].
