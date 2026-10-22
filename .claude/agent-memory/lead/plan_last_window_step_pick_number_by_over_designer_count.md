---
name: plan-last-window-step-pick-number-by-over-designer-count
description: PLAN for a tidy line's last step with one number already moving in a band - pick the 2nd number by counting boards on the far side of the designer in that band (two-sided numbers), reuse a built pass, and queue the Never-idle reopen behind it
metadata:
  type: feedback
---
At the last protected step of a tidy line, where one number already reads closer in a band, pick the second number by
counting, in that band, the boards where ours sits on the side the lever pushes away from. For bends (counted both ways) on
medium boards it was 8 of 11 above the designer, against 6 of 11 below for bundles. Reuse an already built pass
(step 4's straighten) restricted to that band rather than designing a new one.

**Why:** with n=10 the per-band median needs at least 5-6 boards moved past the floor. A lever that acts on only the
boards below the designer (bundles: 6 of 11, 4 above) needs every one of them to move. Step 4's straightening on small
boards overshot (11|12, cuts up to about 1 bend per 10 mm), so the size of the cut matters as much as its sign.
Upper-bound reads on stored routes cost under an hour and need no job.

**How to apply:** in PLAN, run a 10-line script on runs/referee/<release task>/numbers.jsonl (r1 vs designer, clean,
per band). Then pre-create the screen and the Never-idle reopen check, both blocked-by the step's task, so a park does
not cost an empty cycle ([[review-park-last-active-line-never-idle-to-queued-reopen]]). Example: pcb-03uu/p9u2/c0u2, 2026-10-22.
