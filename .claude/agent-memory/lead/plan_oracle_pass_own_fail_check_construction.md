---
name: plan-oracle-pass-own-fail-check-construction
description: When a dry fit passes with the designer's shape but fails with ours, look for spec errors in our construction (e.g. vias on through-hole pins) before stopping the idea (E469 s2)
metadata:
  type: feedback
---
E469: step 1 (designer's exits) fit 26/26, 12/12; step 2 (our exits) 13/22, 1/10. The ribbon cut was the same; only our exit construction differed, and it had two spec errors: a via on every through-hole pin (TH pads are on all layers, no via needed; vias hit the next row's pads) and exit side guessed toward the old ribbon start (joins missed 3-15 mm).
**Why:** stopping then would have blamed the idea for a construction bug.
**How to apply:** oracle pass + own fail → next step tables ours vs designer per pin and fixes the named construction choices; gate in the new step's units (22/10, not 26/12). Stop only if the corrected construction still fails. Related: [[plan-stop-on-patch-not-idea-measure-designer-pattern]], [[plan-gate-stop-mixed-units]].
