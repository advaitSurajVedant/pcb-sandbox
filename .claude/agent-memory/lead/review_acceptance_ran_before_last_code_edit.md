---
name: review-acceptance-ran-before-last-code-edit
description: REVIEW of a scorer step whose checks passed but ran before its last code edit, with a blank result section — not accepted; order rerun via gpu-run first
metadata:
  type: feedback
---
Compare the mtime of each acceptance output (runs/referee/<task>/...) with the mtime of the eval/ files the step
committed. If the code changed after the checks (R11: rulesets.py edited 03:07:59, control 02:59, repeat 02:48),
the committed scorer is untested: do NOT accept, even if every number met the rule. A handoff section still
holding a placeholder (CONTROL_RESULT) plus an empty newest runs/logs file means a check died with the step.

**Why:** R11's fix for karabas-nano (a part pulled into every tile) changed the tiles of every completed type, so
74Logic's "3 identical runs" no longer described the shipped code; the second control was launched at turn ~66 of
68 and died when the session ended.

**How to apply:** ruling = rerun on the committed code, the long check started at the step's FIRST call through
tools/gpu-run (outlives the step), the short one in the foreground meanwhile; name the expected numbers from the
earlier run and allow "or the difference explained by the edit"; a fallback for the board the edit targeted; any
next part only under a call threshold. Also diff per-board fields yourself: a board with a capped type must only
grow (karabas fell 292 -> 226). Related: [[review-exact-value-acceptance-needs-repeat-runs]],
[[plan-no-answer-dead-background-routes-and-dry-run-of-apply]].
