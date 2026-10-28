---
name: plan-stage-replay-go-check-full-route-time-left
description: A last-stage pass that wins on saved final boards may get no time in a full route (E190 Aleste pass needs ~450 s, v40 e14 r1 used 9880 of 9912 s) — check runtime_s vs budget_s before the full-route step and reserve time
metadata:
  type: project
---

A finisher/last pass judged on saved final boards (replay) passed its gate (E190 step 3: 18 closed, 0 new errors;
Aleste 58→41 in 487 s). But the full route already used 9880 of Aleste's 9912 s budget (summary.json rows,
runtime_s vs budget_s), so in a real run the pass would get ~30 s and the replay's gain could not show.

**Why:** a replay hands the stage unlimited or fixed time; the full route hands it only what earlier stages leave.

**How to apply:** before speccing a full-route step for any late-stage change, read runs/eval/<run>/<suite>/summary.json
rows (runtime_s, budget_s) for the target boards. If time left < the stage's replay time, the spec adds a reserve
(E190: R = min(600 s, 6% of budget), cut from the stage that runs to the deadline) and the pre-ruled gate still judges
net opens. Related: [[plan-runtime-vs-budget-finds-early-stops]].
