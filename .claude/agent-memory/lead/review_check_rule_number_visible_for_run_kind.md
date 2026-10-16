---
name: review-check-rule-number-visible-for-run-kind
description: Before fixing a decision rule on a number (e.g. hidden clean counts), check that the role reading it can see that number for that run kind
metadata:
  type: feedback
---
A promotion rule I fixed before the hidden run ("tools/holdout yes AND hidden clean v25 >= v21") could only be read
on its first half: tools/holdout --status prints the clean counts for plumbing only (and cut at 240 chars); for a
real run it prints yes/no, and the counts stay in ~/.local/state/pcb/holdout (human-only). Found by the Referee at
h3 part 2 (c20261015-173220), after the rule was fixed.

**Why:** a rule whose number nobody can read stalls the decision at the last step; only the human can read it then.
**How to apply:** when a PLAN fixes a rule on a number from a human-owned tool, ask in the same bead "which output
line shows it for this run kind" and put the human's reading ([human] line) in the plan up front. Ruling used:
launch anyway (output is kept), promote only once the human reads both counts; Referee files an RFC for the tool.
