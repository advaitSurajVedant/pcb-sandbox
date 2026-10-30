---
name: plan-planner-fit-test-designer-copper-first
description: Plan-first core failed twice in the planner before the layer was tested (E235 overuse 58/53, designer copper itself overused 105/993 edges) → gate every planner+layer step on a designer-copper fit test and an oracle-plan arm
metadata:
  type: feedback
---
Before a planner + layer laying check, require (1) a fit test: the designer's own copper of the same nets, mapped onto the planner's grid, must fit its room model (overuse about 1% or less), and (2) an oracle arm: the layer lays from the designer's paths as the plan. Only then does a NO-GO name the right part.

**Why:** E235 (P8000 PA region) spent 2 steps: step 1 the planner was blind to locked copper; step 2 it saw the copper but its capacities were still below what the designer's own wires use (105 of 993 edges overused at 2.5 mm, 425/2752 at 1.25; finer grid worse, plan overuse 643). guided.py laid 18/44 from an infeasible plan, so the layer was never tested. Lesson was "planner", but two steps went by before that was clear.

**How to apply:** in any core/bundle spec with our own planner, put the fit test and the designer-path arm in step 1 (E236 did: arm K calibrated plan, arm D designer paths). Read: K ok → route; K fails, D ok → planner; D fails → layer. Related: [[plan-laying-nogo-planner-blind-to-locked-copper]], [[plan-partial-oracles-fail-test-full-path-ceiling]].
