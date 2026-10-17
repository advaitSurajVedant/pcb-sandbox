---
name: plan-test-lever-inertness-before-building
description: PLAN rule - when a step must act on an outside tool's input (Freerouting DSN order), spec a 2-board OFF/ON inertness test as PART 2 with a named fallback form, before any fast loop
metadata:
  type: feedback
---
When the next step's lever is an input to a tool we don't control (e.g. Freerouting's DSN net order), the spec's
first routing part is a 2-board OFF/ON test of whether the tool reacts at all (identical .ses / equal unrouted),
with the fallback form named in the same part (e.g. staged routing: bundle nets first, then fixed wires), and the
fast loop only in the next step.
**Why:** grouping step 3 (pcb-ksyd, 2026-10-16) built a switch whose effect was zero by construction; step 4
(pcb-foii) puts the inertness check first so a dead lever costs part of one step, not two.
**How to apply:** with [[plan-check-lever-evidence-on-base-version-runs]]: stored-run table first (PART 1),
inertness test (PART 2), fast loop (step 2). Name the 2 boards by the lever's own count (e.g. >= 1 predicted
bundle each): pcb-foii (REVIEW c20261016-193620) picked dropbot with 0 bundles, so its DSN was unchanged and the
test rested on mppt alone. Freerouting's .ses differ run to run on the same DSN: compare opens/DRC, not bytes.
