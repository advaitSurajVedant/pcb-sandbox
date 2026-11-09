---
name: plan-no-snapshot-claim-check-fr-work
description: Builder said "stage not separable, no import snapshot" (E477 s1) but fr-work/board.dsn (plan wiring sent to FR) and board.ses (FR output) plus older PCB_STAGES runs on the same plan store existed
metadata:
  type: feedback
---
When a builder says a stage can't be separated for lack of snapshots, check the scored run's fr-work/ (board.dsn = wiring handed to Freerouting, board.ses = what it returns) and older builder runs with PCB_STAGES=1 on the same plan store (`find runs/builder -name stages`) before speccing a board run.
**Why:** E477 s1 (11-09) left plan->final as a remainder; the files to locate the stage existed (v64 c3 Aleste board.dsn 1968 wires; E429 r2, E439 c1, E403 stages).
**How to apply:** spec the next step as no-job using those files; name the run of every column (E429 adds a pour guard: compare stages 01-09 only). Line counts in .ses are not wire counts (wires grouped under one net block). See [[plan-builder-remainder-as-cause]], [[plan-stage-snapshots-start-after-fr]].
