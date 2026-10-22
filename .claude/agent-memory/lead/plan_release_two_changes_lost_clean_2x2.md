---
name: plan-release-two-changes-lost-clean-2x2
description: PLAN: boards lost clean across a release that changed 2 things (budget + rule widths) and finish early → 2x2 of stored inputs x budgets names the cause before any lever
metadata:
  type: feedback
---
When a release changed two things at once (e10: 600 s and the designers' wide widths) and boards that were clean in
every old run lose 1-2 opens, and the registered command is deterministic on boards that finish before the timeout
(candidates/<line>.json "deterministic" field), the loss is cause, not spread. Spec PART 1 as a 2x2: old/new stored
inputs (runs/eval/<ver>-<rel>-r1/<suite>/<board>/s0/input.*) x old/new budget, scored the suite's way, with a
reproduce check (new/new cell = the bar's opens). PART 2 = one opt-in switch for the cause found.

**Why:** PLAN c20261021-190712-c1, window step 2 (pcb-qehh): the finisher lever was spent (0 paths), and the bar
report itself said "one run cannot tell time budget from spread"; the s0 folders keep both releases' inputs.

**How to apply:** check the "deterministic" note and the runtimes (under 90 s of 600 s) in the bar rows before
calling a loss "spread". Related: [[plan-check-lever-evidence-on-base-version-runs]], [[review-compare-counts-from-same-stage-field]].
