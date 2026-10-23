---
name: plan-speed-step-index-not-constant-factor-in-subclass
description: PLAN a 2nd speed step after a constant-factor fix missed its gate - read the hotspot for a linear scan over laid items, spec an index in the line's own subclass, never in the champion's shared module
metadata:
  type: feedback
---
When a speed step's constant-factor change (bbox early exit) halves the calls but the made count barely moves
(bcvs step 8: 140 vs gate 168, karabas 25 = 25), Read the hotspot (~25 lines): a loop over everything already
laid (stubs._pt_ok over ck.kept) grows with progress, so the next step is an index, not another constant factor.

**Why:** the shared base class (router/fr_keepout/lanes.py Checker) is the champion v40's code; an edit there would
change the champion's runs. The core subclasses it (router/bundle_core/model.py).

**How to apply:** spec the index in the line's own subclass (override the insert method, reset in the rebuild),
exact tests unchanged, same-results check on boards that finish before the deadline, and say "do NOT edit
<champion module>" in the bead. Also check the builder's same-results script swaps every file the change touches
(bcvs8_same.sh swapped stubs.py only). Heredocs in Bash are refused by the guard: Write the script file.
