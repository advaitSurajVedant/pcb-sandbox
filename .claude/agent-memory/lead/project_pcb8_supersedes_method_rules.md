---
name: project-pcb8-supersedes-method-rules
description: pcb 8.0 (2026-10-23 19:35) replaced method lines, plateau windows, park clauses and measuring caps with directives + experiments in tools/lab.py; older memory entries on those are history
metadata:
  type: project
---
pcb 8.0 started 2026-10-23 19:35: owner messages are directives (lab.py directive read), all work is an experiment
(lab.py exp, 2-6 builder steps, at most 3 open), Freerouting step frozen (bug fixes only), scorer frozen unless the owner
asks. Method ledger, plateau/park/reopen rules and the measuring cap are archived (docs/before-8.0/).
**Why:** the owner judged that the rulebook parked their advice (46 parks, the neural net never ran) and planning cost
half the spend (docs/PCB_V8.md).
**How to apply:** treat memory entries about parks, windows, M1-M3 protected budgets, measuring caps and "Never idle
fix on fallback" as history; only their factual parts (tool quirks, scoring facts) still hold. Keep PLAN to ~15 calls.
The first 8.0 PLAN put E059 (core hand-off) at P0, E060 (net data) P1, E061 (open spaces in the core, D001) P2.
