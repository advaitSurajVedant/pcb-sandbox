---
name: plan-referee-task-blocked-by-registering-task
description: PLAN when a builder read step may register a version this cycle — pre-create the Referee's score task with --deps blocked-by:<builder task> so it opens on close; plus data facts for learning bets
metadata:
  type: project
---
Pre-create "[E<n>] score <version>" for the Referee with `bd create ... --body-file <spec> --deps blocked-by:<builder task id>`; spec says "not registered → close it". `bd ready -l role:referee` returns [] until the builder closes, so the Referee never claims early and never waits a cycle. (bd help: bare id / blocked-by:id = THIS depends on id; blocks:id = reverse.)

**Why:** E059 c20261023-202422: the read and registration happen in the builder step after PLAN; without a ready task the Referee would idle a full cycle.

**How to apply:** any PLAN where the next builder step ends in "register if rule holds". Also: bash with `$(...)` or chained bd updates gets refused by the permission check — one bd call per Bash call, specs via Write + --body-file.

Data fact (E062 step 1, 10-23): data/boards has 109 boards with copper but only 19 are designers' boards (90 synth-planted); the 56 labelled pcbench boards have no designer copper. A learning bet premised on "200+ designer boards" is wrong; check counts before speccing. Builder logging one step twice → `lab.py exp budget E<n> --add 1 --why "..."` (not --budget). See [[plan-one-job-slot-tiny-net-foreground]].
