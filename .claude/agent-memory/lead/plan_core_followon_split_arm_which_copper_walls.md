---
name: plan-core-followon-split-arm-which-copper-walls
description: Core exp P1 failed only on side share (E214 .38-.41 < .45) with full route never run while 4 pre-laid tests lost on karabas → follow-on full route with ALL vs TRUNK arms
metadata:
  type: feedback
---
When a main-bet core exp ends at budget having passed its count/DRC bars but failed a shape bar (E214: 72/87 laid, 0 new DRC, share .38),
and the full-board route was never run, the follow-on (E216) is the full route, with an arm split that names which copper walls the
others in (ALL laid wires vs TRUNK-only, rescued wires left to Freerouting). Prior pre-laid copper lost 4x on karabas (E197/E200/E202/E207),
so the check counts opens whose blocking wires belong to bundle nets.

**Why:** a repeat of "fixed copper before Freerouting" needs a why-new and an arm that tells the parts apart, else it's the same lesson again.
**How to apply:** spec launch only when the builder slot is free (fast-loop job), else a launch bead; `lab.py exp budget E<n> --add N --why` (not --budget).
Related: [[plan-prelaid-copper-shifts-cause-to-via]], [[plan-builder-slot-job-reader-last]].
