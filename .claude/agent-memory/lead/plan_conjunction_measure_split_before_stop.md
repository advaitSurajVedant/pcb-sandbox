---
name: plan-conjunction-measure-split-before-stop
description: A diag's "designer one layer AND 0 vias" = 0/13 hid that the designer used 2 layers with 0 vias (layer change at through-hole pins, E609 P8000); split conjunction columns from stored json before writing the stop lesson
metadata:
  type: feedback
---
Before stopping a diagnose on a NO/MIXED word, split any conjunction column ("A and B") from the stored json myself (one python call).

**Why:** E609 step 2 read "designer one layer 0 vias: 0/13" on P8000, which looked like "designer uses vias too". Split per net: designer 2 layers + 0 vias on 12/13, 1 via total v our 26 — layer changes at through-hole pins. That split gave the next D012 experiment (E611 per-leg re-lay) instead of a filler or think.

**How to apply:** print row keys of the step json, count each part of the conjunction separately per board, quote with its rule. Also: a check that differs by rule (through-hole "both pads" 0/40 v "any pad" 24/40) is quoted with the rule, never bare. Related: [[plan-summary-measure-blind-per-net]], [[plan-diag-measure-needs-control-rate]].
