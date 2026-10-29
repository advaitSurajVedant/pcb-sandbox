---
name: plan-scoring-job-predates-shared-fix-stop-rereg
description: Referee job launched on a version whose router commit predates a just-found shared-code bug fix (v56 c59c6b8d vs E208 fix 66a6bc35) → stop it via the Referee, re-register on fixed tree, score both versions in one job
metadata:
  type: project
---
2026-10-29 E208: builder found the 3 small-board loss (beast-phat/deskbot/flypi) came from a shared default (keepout widen = E169 gap rule) every post-v40 version carried; v56's Referee job had launched 5 min before the fix landed.
**Why:** an 8 h score of a version that loses boards for a reason outside its idea gives a no-gain verdict and needs a rescore anyway.
**How to apply:** when a builder fixes shared code, compare each running/queued scoring plan's router_commit with the fix (`git merge-base --is-ancestor <ver> <fix>`, plan json in runs/referee/<task>/). `tools/gpu-run --stop` refuses other roles' jobs ("not a lead job") → retitle the referee's in_progress task "FIRST stop ... close superseded", builder re-registers on the fixed tree, one referee task with deps on all registrations. See [[plan-referee-polls-job-skips-no-job-task]].
