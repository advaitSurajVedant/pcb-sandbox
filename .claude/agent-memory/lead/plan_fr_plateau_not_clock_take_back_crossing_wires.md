---
name: plan-fr-plateau-not-clock-take-back-crossing-wires
description: PLAN 10-26 — a "clock vs copper" diagnose arm is ruled by Freerouting's pass lines (plateau after pass 1 = not clock), read them yourself; then E140 take-back + E141 data-first learn
metadata:
  type: feedback
---
When a diagnose arm asks "was Freerouting short of time", rg its fr-work/freerouting.log pass lines yourself
before the builder's read: E138 arm A karabas went 269 -> 204 unrouted in pass 1, then 203/202/201 over passes
2-5 with violations constant (317) = a plateau, not the clock. Board ended 137 open (>80 pre-ruled) -> stop.

**Why:** the job had ended, the read task was open; lead read + stop saved a builder step (memory
[[plan-job-ended-rule-clear-lead-reads-and-stops]]). Same plateau shape killed E139's FR re-lay (P8000 24/50 by pass 6).

**How to apply:** for any "more FR time" arm, compare unrouted after pass 1 vs last pass; <5% change = not clock.
Follow-up pattern used: main bet takes back only the planned wires crossing left connections' airlines
(T single / U bundle = D003 arm), learn exp starts with a data table + plain baseline and a ">= 8 boards" stop gate
(D006 "data first"). exp new output hides the created id: confirm with brief's OPEN EXPERIMENTS.
