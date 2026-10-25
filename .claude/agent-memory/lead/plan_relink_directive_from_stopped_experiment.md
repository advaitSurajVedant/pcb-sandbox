---
name: plan-relink-directive-from-stopped-experiment
description: A directive whose linked experiments all stopped/finished reads "planned" in the brief; re-link it with directive read --exp listing ONLY open experiments (a done one is refused)
metadata:
  type: feedback
---
When the brief shows a directive as "planned" and its only experiment is stopped (D005 → E060, 10-23), it looks parked to
the owner. Re-run `python3 tools/lab.py directive read D<n> --exp E066 --reading ... --plan ...` with a plan that names
the open experiments and their next step. The comma list works, but EVERY id must be open: listing a done one
(E059,E065,E066 on 10-24) is refused ("E059 is done: link an open experiment"); past links stay on the record anyway.
No open carrier yet (diagnose E087 just stopped, 3 slots full, 10-24 17:00): `directive read` WITHOUT --exp is accepted
(reads "planned"); say in --plan which cycle the fix's first step runs and what frees the slot; draft the fix exp's
fields in comms/plans/ so the next PLAN runs `exp new` + bead in 2 calls.

**Why:** the owner's rule is never park a directive; a link to a dead experiment reads as parked on the dashboard.
**How to apply:** at each PLAN, scan the brief's directive lines for "[E<n> stopped]" only; re-link in the same PLAN,
right after `exp new` (the new exp shows "planned" until its first step). One bash call per lab.py/bd command: a
`for` loop with $var or several `;`-chained pipes gets a guard block; apostrophes in bd --append-notes text too.
After a run of "lay it first" core experiments that cost champion-clean boards (E059, E065), the switch that worked as
a plan: act LAST on the champion's stored end boards, only where opens remain (inert on clean ones), see E066.
