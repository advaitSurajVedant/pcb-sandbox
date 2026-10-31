---
name: plan-new-counter-check-totals-before-rule
description: A builder's new once-counted bundle counter (E255) dropped the designer total 35808→9213 mm and read 0 on P8000's 8-wire bus; check totals vs the old counter before acting on its rule
metadata:
  type: feedback
---
Before acting on a new measuring script's split rule, compare its totals with the old tool and look for boards that read 0.
E255's once-counted counter: designer 35808 → 9213 mm (once-counting explained ~2x, not 4x), P8000 0 mm on all bundles. Its split (A 49 / O 39 / L 11%) still picked E256, and the counter fix went in as part A of E256 s1 (bounded 20 min).
**Why:** a counter that drops pairs can hide a board (P8000 was the core's main board) and skew which cause looks largest.
**How to apply:** at PLAN, read raw totals and zero rows of any new table; put a bounded counter check as part A of the next bead, not a separate exp.
Tool fact: `lab.py exp new` takes the subcommand right after `exp` and the idea flag is --hypothesis (not --idea); 3 calls lost on 10-30.
Related: [[plan-bundle-score-counts-bus-per-chip-pair]]
