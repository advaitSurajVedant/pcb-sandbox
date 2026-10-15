---
name: plan-rescope-method-to-routable-form-and-routes-outlast-steps
description: PLAN that cuts a big method (v27 planner) to its smallest routable form, 2 parts a step; routed fast loops outlast a builder step, so spec them via gpu-run on the previous step's commit; hooks docs reachable by WebFetch
metadata:
  type: feedback
---
PLAN c20261014-221729 (~$1.6, 30 calls). v27 had 4 builder steps left before the 6-step plateau and step 2 did 1 of
5 parts. I cut it to groups + one corridor per group (widest first, one layer) + lanes as fixed wires into
Freerouting; via blocks, order, pull-tight, repair loop to v28+. Each step spec: 2 parts, each with a stored file
and a number; I wrote the remaining step map (3..6) into the bead note and the ledger row.

**Why:** builder steps last 40-125 s (Sonnet, 15-26 turns); a 600 s place-and-route fast loop cannot run inside one,
and background processes die with the step.
**How to apply:**
- A routed fast loop in a spec: launch with tools/gpu-run on code the previous step committed, read when done;
  allow one extra step only to read the batch. Better (PLAN c20261014-235305): the launch step ends at the launch and
  the side-line block runs while the batch does; the next router step reads it. A step may run 90 min
  (tools/cycle.py --timeout-min), so 1-2 single-board 300 s routes fit in the foreground (one per call, Bash
  timeout 600000); only background jobs die with the step.
- When I create a side-line block task ahead of time, keep it P1 and write "PLAN sets it P0 after step N; the
  in-progress task waits" in both beads, because the builder always resumes its in-progress task first.
- Claude Code docs: WebFetch https://code.claude.com/docs/en/hooks works from the lead (the supervisor's docs tool
  could not reach it). Use it to check hook RFCs before passing them to the human.
- Bash heredocs with several top-level statements can trip the guard's parser ("Parser skipped input"): write memory
  files with Write, index lines with Edit.
Related: [[review-builder-steps-short-one-part-per-step]], [[planning-rules]].
