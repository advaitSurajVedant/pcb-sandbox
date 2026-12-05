---
name: plan-builder-code-claim-check-version-map
description: Builder diag said "no pass tries free opens" (E569) but v73's map runs own_finisher (all opens) + E190 last pass; check version show + __main__ gating before building on a "nothing does X" claim
metadata:
  type: feedback
---
A builder "no caller does X" claim can miss a stage: E569 searched router/fr_keepout for maze_finisher/grouped_vias, missed router/finish/own_finisher.py (lays every open) wired at router/fr_keepout/__main__.py:175-195 by env (PCB_OWN_FINISHER, PCB_E190).

**Why:** I nearly opened a "lay free opens with our finisher" exp that v71/v73 already run; the real question was why the existing stage loses it (E570 diag).

**How to apply:** before an exp built on "no stage does X", run `lab.py version show <full name, e.g. fr-keepout-v73>` (stage list + env) and rg the router's __main__ gating. Version names are full (`fr-keepout-v73`, not `v73`).
