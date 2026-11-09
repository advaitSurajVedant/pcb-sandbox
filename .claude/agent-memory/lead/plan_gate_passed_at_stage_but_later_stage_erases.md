---
name: plan-gate-passed-at-stage-but-later-stage-erases
description: Planned copper gate passed at import but legalize/reroute erased it (E465 s7 777->310->94->63 mm) → split removals by violation type and dry-run LOCKED on saved snapshot before launching
metadata:
  type: feedback
---
When a "reaches the board" gate passes at one stage (E465 s7: 777 sbs mm at 01-import, bar 611) but the builder's stage table shows later stages erasing it (legalize 50/98 segs, reroute 17 more, final 63), don't launch on the earlier gate. Spend one no-job step: split the removals by DRC type and other side (foreign routed / pads-input / other ribbon / dangling), and run legalize alone on the saved snapshot with the keys in legalize.LOCKED. LOCKED only wins vs foreign routed copper; vs pads/input or dangling it can't help legally.
**Why:** a full launch at $127/$140 would only confirm the loss; LOCKED semantics (offenders(), E289/E291) decide if a lock is even legal.
**How to apply:** write the changed GO criterion in STATUS Next explicitly (don't silently switch). See [[plan-arm-fail-check-input-reached-board]].
