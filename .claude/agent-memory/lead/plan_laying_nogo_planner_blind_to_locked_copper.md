---
name: plan-laying-nogo-planner-blind-to-locked-copper
description: E235 lay-only NO-GO (7/24 nets) came from plan.py Grid counting only pads + edge as blocked, while guided.py avoids the locked copper; check the planner's free map before trusting a laying failure on a board with locked copper
metadata:
  type: feedback
---

When our planner (router/core/plan.py Grid) is reused on a board that already has copper (locked designer copper,
a routed board), its free map marks only pads and the board edge (lines 87-99, 10-30); guided.py lays around the
input's tracks. E235 step 1: plan overuse 58, laid 16/44 connections, 7/24 nets, PA bus 2/8 → builder called NO-GO
by my early-stop rule. The test was void: the plan routed through occupied cells.

**Why:** plan.py was built for plan-first on empty boards (E209: UTIL 0.75 fit 95% of designers' mid-route edges
on whole boards); any setting with existing copper breaks that assumption silently.

**How to apply:** before accepting a NO-GO from plan + lay on a non-empty board, rg the Grid's free map for tracks/vias.
If blind: keep the exp open, next step = copper-aware grid flag in the job (shared default unchanged) + a fit test
(designer's own copper of the same nets on our grid) so the next NO-GO names planner vs layer. See
[[plan-prelaid-copper-shifts-cause-to-via]], [[plan-arm-run-without-its-flags-void]].
