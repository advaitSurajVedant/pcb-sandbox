---
name: plan_unlock_arm_check_fixed_items
description: An "unlocked" control arm made by dropping one lock flag may still be fixed by the plan file's per-wire type; spec a dry-run count of fixed DSN items per arm
metadata:
  type: feedback
---
E491 s1 (11-10): arm P = "C minus E487_LOCK_BUS" would still have the bus fixed in Freerouting, because make_plan writes type="fix" per segment (trunk_fix.apply) and LOCK_BUS only touches legalize/dangling. Builder stopped on the stop rule, costing a step; budget 3->4.

**Why:** lock state lives in several places (plan type, env lock, merge-back); one flag rarely removes all of it.
**How to apply:** when a spec says "same as X but unlocked/movable", name the lock sites and put a dry-run gate in the write step: fixed DSN item count per arm (expected numbers) + env diff. Related: [[plan_control_arm_lock_lost_void_call]], [[plan_confound_runpath_control_arms]].
