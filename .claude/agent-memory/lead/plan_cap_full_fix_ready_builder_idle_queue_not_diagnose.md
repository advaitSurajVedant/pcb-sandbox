---
name: plan-cap-full-fix-ready-builder-idle-queue-not-diagnose
description: Diagnose pre-rules a fix (E150 -> segment-only delete) but cap is full (scoring+main+learn) and builder waits ~1 h on a job: queue the fix for the next freed slot, don't invent a 4th diagnose
metadata:
  type: feedback
---
When a diagnose ends on its pre-ruled "build the fix" branch while all 3 slots are held (one scoring, main bet, learn bet) and the builder only waits on a running job, stop the diagnose with the numbers and name the fix in STATUS Next for the next freed slot (main-bet stop or scoring verdict). Do not open another diagnose on the same part just to fill the builder (E146/E147/E150 were already three in a row on legalize).

**Why:** a diagnose chain on one part looks like stalling (D005), and an idle builder for one cycle while a job runs is cheap; the fix needs a slot, not more measuring.

**How to apply:** also defer the job-bound tasks (launch + read) to the job's estimated end in Z and estimate from finished boards' elapsed/budget (E148 karabas 3241 s of 1857). Check easy bug causes first with one rg (FR THREADS=1 already in eval/baselines/freerouting.py, so -mt is not the cause of FR clearance misses). See [[plan-router-breaks-own-rule-check-width-import-first]].
