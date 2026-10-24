---
name: plan-relink-directive-from-stopped-experiment
description: A directive whose only linked experiment stopped reads "planned" in the brief; re-link it to the open experiments with directive read --exp E1,E2,E3
metadata:
  type: feedback
---
When the brief shows a directive as "planned" and its only experiment is stopped (D005 → E060, 10-23), it looks parked to
the owner. Re-run `python3 tools/lab.py directive read D<n> --exp E059,E061,E062 --reading ... --plan ...` (the comma list
works; each must be open) with a plan that names the open experiments and their next step. Status turns "active".

**Why:** the owner's rule is never park a directive; a link to a dead experiment reads as parked on the dashboard.
**How to apply:** at each PLAN, scan the brief's directive lines for "[E<n> stopped]" only; re-link in the same PLAN.
Also: a chained bash with apostrophes in bd --append-notes text gets a guard block; send each bd update as its own call.
