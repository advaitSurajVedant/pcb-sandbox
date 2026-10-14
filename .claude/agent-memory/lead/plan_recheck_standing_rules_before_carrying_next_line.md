---
name: plan-recheck-standing-rules-before-carrying-next-line
description: PLAN that orders a step my own Next line has carried for several cycles: re-check it against standing rules (here the PIN RULE) before ordering; a carried line can drift from a rule
metadata:
  type: feedback
---

PLAN c20261014-160431 (~$2.0, 25 calls). Three plans and reviews in a row carried "the record step: four w1
RELEASES lines + h3". The PIN RULE (PLAN c20261013-174018) says the place suites' release line records the pin
(eval/e2e.py INNER_ROUTER) and waits for the pin reading. I found it only by grepping "PIN RULE" in recent plans
before writing the order; ordered the two dev lines only and wrote the correction into Now, Next and methods.md.

**Why:** a Next line copied cycle to cycle loses the conditions of older rulings; ordering from it would have
recorded place lines (and h3, whose placement path runs the pin) that a pin move would make stale.

**How to apply:**
- Before ordering a long-carried step, rg the standing rules it touches ("PIN RULE", "runs rule", "put-up rule")
  in comms/plans/methods.md History and the newest plans; quote the clause in the order.
- Check the order's expected test counts yourself (one `tools/q uv run pytest -q <dir>`; this repo's -q log has no
  summary line: count the marks) so a "stop on other counts" clause cannot stop a step on my own wrong number.
- A tooling patch for the human (tools/): test `git apply` on a scratch copy outside the repo (script file, the
  sandbox blocks $VAR in inline commands); write the request myself if the patch exists.

Related: [[plan-record-step-plus-scratch-build-and-write-area-check]], [[plan-yes-arrives-order-apply-step-only]].
