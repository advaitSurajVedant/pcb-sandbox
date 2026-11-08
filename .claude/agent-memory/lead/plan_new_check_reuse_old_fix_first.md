---
name: plan_new_check_reuse_old_fix_first
description: A new lay sub-check failing on pads (E448 bends 0/29) — first ask whether it reuses the earlier true-shape pad fix (E343/E350) before measuring designer copper (E451)
metadata:
  type: feedback
---
When a new mechanism's own spacing check fails on pads (E448 bend lead-in/out: in:pad 63, out:pad 64, trunk 0), the first step of the follow-up diagnose is a code read: does the new check go through the earlier fix (E343_PADFIX/E350_FIX true-shape pad check; E345: designer copper 0 pad stops)? Older check → bugfix, rerun table; same check → run designer's copper through it at the exact failing sites.
**Why:** `exp similar` scored E343 at 0.26 only; the advisor caught it. New sub-checks are often written fresh and skip old fixes.
**How to apply:** for any "fails on pads/clearance" lesson, rg the past fix's env flag in the new code before specing a measurement. Also: a launch-then-read on the last budget step → extend once at PLAN with the reason (E450 3->4).
