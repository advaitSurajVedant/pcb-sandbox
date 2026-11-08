---
name: plan-finisher-no-path-vs-autopsy-path
description: Last pass (gridroute) "no path" on opens the autopsy calls via-class on the same copper → diagnose needs per-net reason + a relaxed arm, not a bare table (E434→E435)
metadata:
  type: feedback
---
v63 r3 Aleste: last pass tried 60, kept 11, no path 43 (all 21 via opens). The autopsy finds a via path on that copper, and Freerouting "routes 17/19 alone" only on an EMPTY board, so it isn't a like-for-like comparison.
**Why:** a 21-row "no path" table would repeat the aggregate. Only a per-net reason (cap hit vs exhausted, vias on in fallback.grid_extra_args) plus one relaxed arm names the setting to fix.
**How to apply:** when a diagnose is over budget after +1, stop it with the aggregate lesson and open a new diagnose whose done-when is the reason split. The "write" bead (P0, no job) is a dependency of the launch bead.
