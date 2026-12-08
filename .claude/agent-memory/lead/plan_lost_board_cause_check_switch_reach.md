---
name: plan-lost-board-cause-check-switch-reach
description: E599 Driverino lost on own pick; builder said repair v load not separable, but equal layout shas + switch reaching only the placer command settle it as load on the trial route
metadata:
  type: feedback
---
When a board is lost after a new switch, check where the switch reaches (rg the flag) and whether the inputs to the failing step are byte-identical before accepting "cause not separable" or starting a per-board gate.
**Why:** E599 (12-08): Driverino own pick changed (4 opens x3). Builder and Referee wrote "repair or load, not separable; gate the repair per board". But all 4 candidate layout shas were equal with and without the repair and --copper-contact only reaches the placer command (place_search.py:185). So the cause was the trial route under suite load (v4-spread2 trial 11 at the 255 s cap v 4 alone x3). The record's clean Driverino was a load accident; the trial router v21 and final v74 disagree (icm4 trial 7, final clean 3/3).
**How to apply:** Fix = E601, fallback over the already-placed candidates with the final router on an unclean final route; not a gate, not a pin of the record's variant (a new board has no record). A job that runs trial routes must run alone (VOID otherwise). Log every candidate's trial value, not only the winner. Related: [[plan-same-sha-with-pinned-variant]], [[plan-check-gap-between-gain-and-loss]].
