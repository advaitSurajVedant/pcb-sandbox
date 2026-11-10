---
name: plan-import-loss-whole-plan-locate-stage
description: E493 IMPORT LOSS call (whole plan absent at 01-import, designer seed survives) → extend +1 no-job to name DSN/SES/import stage + entry path before any fix or new core
metadata:
  type: feedback
---
When a diag calls "lost between load and first snapshot" without naming the stage (E493 s1: 1 of 10309 tracks at plan
midpoints; P's designer seed kept 325 mm in the same job), extend once (+1, no job) to check DSN, SES, import in turn
plus entry path per arm (seed-movable v fixed v plan type) and clash counts. Don't spec the "use P's seed path" fix
before the strategy step; mark the arm's number VOID in STATUS for the owner.

**Why:** E477/E478/E481 lost plans at the same unlocated stage; fixing blind repeated it. An arm whose plan never reached
the board says nothing about the planner.

**How to apply:** any "plan arm = plain" result: first check the plan is on the first snapshot. lab.py has no exp note
op; budget extension is `exp budget E<n> --add 1 --why`. Related: [[plan-fr-rips-plan-check-why-before-fix-type]].
