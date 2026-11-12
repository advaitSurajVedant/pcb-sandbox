---
name: plan-alone-plain-resets-baseline
description: Plain alone matched champion (E514 A0 33 v v63 33-36) while the shared-machine "gain" arms (E511 S 32-49) only matched plain alone; re-gate arms against the alone baseline
metadata:
  type: project
---
11-12: e511alone A0 (plain, --jobs 1) left 33 opens on Aleste; under 6-at-once plain left 46-54. The E511 GO (S 32-49 v A 46-54) was measured under load, so S's best seed equals plain alone.
**Why:** Aleste runs are clock-bound; load cuts Freerouting passes (6 v 8), so any arm that does less work under load can look better.
**How to apply:** gate any Aleste-size arm against the plain-ALONE number (here S1 <= 26), read the finished half of an alone job at PLAN (A0 done before S1) and close the diagnose then; require route_s v budget per run in multi-run reads (E513). Related: [[plan-rig-runs-hit-clock-check-load]].
