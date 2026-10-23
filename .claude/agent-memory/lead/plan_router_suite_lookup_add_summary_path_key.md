---
name: plan-router-suite-lookup-add-summary-path-key
description: PLAN when a router reads suite-side data keyed by board id (required.json) and the harness layout broke the lookup — fix the id order AND add a summary key saying which path ran
metadata:
  type: feedback
---
When a router looks up per-board data by board id (bundle core: eval/suites/rs/<suite>/<id>/input.required.json via
fr_keepout.plan_input.required_path) and the Referee's harness puts the input in <board>/s0/, spec the id order
(parent, pcbench__parent, grandparent, pcbench__grandparent), leave the champion's shared module unchanged, and add a
key to the router's summary line ("req": "list"|"proxy") so the screen report lists boards where the fallback ran.

**Why:** builder runs (runs/suites/dev-v2/<id>/input.kicad_pcb) hit the list; the harness fell back silently, so
builder numbers would not carry over (pcb-yca1 PART 0, 2026-10-23). The hidden test has no list: the fallback must stay.

**How to apply:** check on one copied s0 layout with a core-only call before any board run; the Referee reads the key
from candidate.log without a kit change. Related: [[plan-milestone-metric-needs-router-summary-line-and-read-kit]].
