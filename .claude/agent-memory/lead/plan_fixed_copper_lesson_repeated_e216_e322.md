---
name: plan_fixed_copper_lesson_repeated_e216_e322
description: E322 spent 6 steps relearning E216's lesson (fixed bundle copper before Freerouting walls off layer changes; Aleste 125 vs 46 open) → next core try = same lay, movable trunks (E329)
metadata:
  type: project
---
E322 (11-03, 6/6 steps): Aleste trunks fixed before Freerouting: all 1968 segments intact, side by side 18307 vs 15957 mm, but 125 open vs control 46 (via 103 vs 36); loss already at FR's import snapshot (158 vs 73, via 112 vs 31). E216 (10-29) had the same lesson on karabas-nano/P8000 ("fixed bundle copper laid before routing is the part that fails"). `exp similar` showed E216 only at 0.40 when opening E329, never when E322 was opened (its idea was worded as a lay problem).

**Why:** each fixed-copper lay was judged on its lay quality (pairs laid, shorts), while the cost shows up in what the fixed copper blocks (layer changes of crossing nets).
**How to apply:** when a core experiment pre-lays copper as fixed, its step-1 check must include the FR-import snapshot opens by cause vs the control (a 5-min session is enough), before the multi-hour run. E329 tests the remaining form: same lay, trunks as normal wires or shove_fix. If E329 also fails (FR rips the trunks or opens > 55), the pre-laid-trunk line is done; plan in the router's cost instead. Related: [[plan_fr_ignores_fixed_copper_start_at_pad]], [[plan_per_wire_layer_before_stopping_lay]].

**Follow-up 2026-11-04 (informational, builder numbers):** E329 U, same trunks handed over MOVABLE + pass on: Aleste 38 open (via 29) vs plain 46, fixed 125; side by side 21346 mm vs 15957. Hand our plan to Freerouting as movable copper, never fixed; await Referee screen (pcb-s0xs7).
