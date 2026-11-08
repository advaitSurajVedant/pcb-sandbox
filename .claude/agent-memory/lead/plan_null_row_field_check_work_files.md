---
name: plan-null-row-field-check-work-files
description: A null arm field in a running job's rows (E428 block_first null) is not proof the arm was skipped; check the work dir for the stage's files first
metadata:
  type: feedback
---
E428 s2 rows had block_first null on every arm-on board, which looked like the void-arm bug (E365). The work dirs held fr-work/stage1.ses and freerouting-stage1.log, so stage 1 ran; the launcher just never got the info key (null in s1 too).

**Why:** calling a job void from a row field would have thrown away a 2.5 h main-bet run.
**How to apply:** at PLAN, when an arm field is null, `rg -l stage1 runs/builder/<exp>/<tag>/work/` before any void call; spec the read to take the numbers from the logs. With both slots busy and 3/5 rows in, a P0 partial read (+1 budget) keeps the builder on the main bet.
