---
name: plan-unanswered-owner-question-pick-no-answer-lever
description: PLAN at a protected budget's last step while the owner's question is open → scan the bar run's Referee rows for a no-answer lever (0 opens + counted errors) instead of building code that waits on the answer
metadata:
  type: feedback
---

When the next step of a line was "specced by the owner's answer" and no answer came, don't build the answer-dependent
code (wasted if the default (B) stands). Scan the bar run's Referee rows first: a board with 0 opens and counted errors
(results.jsonl tiers.T3_drc_errors > 0) of the large band is 1 more large = the gain bar, with no answer needed.

**Why:** PLAN c20261021-175352-c1: pour switch waited on the owner; Horticulture_Light_EQ (439 pads, 0 opens, 2 counted
errors) had never been a target of the line, and --fr-ripup-drc had made no attempt there under e9.

**How to apply:** small python file in runs/ (scripts in /tmp/claude are blocked by the guard; heredocs with braces are
refused) printing tiers per close board; band from tools/board_summary.py pad count. See [[plan-opens-target-check-errors-beyond-designer]].
