---
name: plan-owner-new-plan-with-own-beads
description: PLAN when the owner commits a new plan and pre-creates its beads (bundle-core 2026-10-23) — retitle, step plan to the first milestone, STEP 0 guards, fold running checks
metadata:
  type: feedback
---
When the owner's new plan arrives with beads already created (bundle-core: pcb-bcvs/yca1/31sp, 2026-10-23):
- Keep their beads (don't duplicate); retitle with the line prefix and append a step-by-step plan to the first
  milestone in the main bead's notes (per step: what, done-when, table path; close at the milestone).
- Downstream beads that "start at M1" or "score v1" are ready at once → STEP 0 guard note (not open-claimable work).
- A check already running on the old line keeps its pre-ruled gain/no outcomes, but drop any "new window" clause
  when the plan says "small fixes only"; the old line's status becomes FALLBACK.
- Put the prior art's lesson in the spec (v27: lanes fixed into Freerouting never cut opens).
**Why:** the owner's beads were broad (12 steps, one paragraph); a fresh builder needs per-step done-whens.
**How to apply:** any plan change commit (git log -- program.md) with new labels; see [[plan-human-reopen-new-approach-as-new-line]].
