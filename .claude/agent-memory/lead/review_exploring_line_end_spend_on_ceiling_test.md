---
name: review-exploring-line-end-spend-on-ceiling-test
description: REVIEW speccing an exploring line's last protected steps with no gain yet: spend them on a ceiling test (the designer's own labels as input, upper bound, never a version) with a pre-ruled park
metadata:
  type: feedback
---
When an exploring line reaches its last 2 protected steps with no gain (grouping model, 6 of 8, 2026-10-21: learned
groups tie a plain guess, routing with them ties the champion), spec the remaining steps as a ceiling test: feed the
router the designers' own answer (data/grouping/labels bundles) on the boards it leaves unclean, plus 2 clean controls,
as an opt-in source marked "upper bound, never registered". Pre-rule the read: cleans none -> park at the last
protected step (better inputs cannot gain there); cleans one -> that board is the cluster.
**Why:** a ceiling test decides whether the line can gain at all, in 2 steps, instead of a third model variant.
**How to apply:** check first that the labels exist on each target (jq the bundle count; all 3 had 6-15); keep its job
short (5 boards) and note in the next line's bead to route only after it ends (one job per role, shared CPUs).
Related: when a check fails a second time ([[review-last-line-parks-ask-human-with-default]]), write a new RFC with
the default = what the rule already does, and defer the measure that would follow if the share is above the cap.
