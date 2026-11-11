---
name: plan-step-count-doubled-and-bd-notes-overwrite
description: lab.py counts a builder's start and end notes as 2 steps (E506 showed 4/4 after 2 real steps); bd update --notes replaces the notes, use --append-notes
metadata:
  type: feedback
---
lab.py's exp step count includes the builder's start and end notes, so one builder step can count as 2 (E506 showed 4/4 after s1 and s3, on 11-11). Before stopping an exp as over budget, count the real steps; correct the budget with `lab.py exp budget E<n> --add N --why "..."` (it takes --add, not a number given as a plain argument).
`bd update <id> --notes` REPLACES the notes and cannot undo it (.beads is a dolt store, not in git). Always use `--append-notes`.
**Why:** On 11-11 07:05 I wiped pcb-jdyh0's builder notes by mistake.
**How to apply:** At every PLAN, use --append-notes when updating a bead, and check the step notes before calling an exp over budget.
