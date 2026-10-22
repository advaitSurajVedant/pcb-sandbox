---
name: plan-optin-switch-must-be-inert-where-it-acts-on-nothing
description: Spec every opt-in router switch to take no budget/time on boards where it acts on nothing; a screen loses on one flipped board otherwise. v38 pours lost Horticulture.
metadata:
  type: feedback
---
When speccing an opt-in router stage (pour, second pass, cleanup), require it to reserve no router time and leave the
route byte-identical on boards where it keeps nothing; its fast loop then checks 1-2 clean controls show only a
"skipped" line. Honor the pre-ruled screen word even when the target cleaned.

**Why:** v38 (--power-pour) cleaned its target mppt-2420 in the e11 screen, but its reserve cut every board's router
budget 560 -> 530 s; Horticulture (clean 3 of 3 under v37) ended 2 opens short with no pour on it -> NO GAIN by the
pre-rule, line parked (PLAN c20261022-024658-c1). One run cannot tell spread from the switch.

**How to apply:** put "untouched where it acts on nothing" in the submit rule (tidy-small pcb-cjgt clause (d));
reopen clauses for such a park name the zero-cost form. Related: [[plan-test-lever-inertness-before-building]].
