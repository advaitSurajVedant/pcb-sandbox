---
name: plan-check-launch-path-and-submit-rule-matches-program
description: PLAN c20261015-050242 - a REVIEW-ordered gpu-run launch named a scripts/ path (exit 64), and a vague "1 target gains" submit rule fell short of program.md's "fixes a target"; widen targets to the closest boards
metadata:
  type: feedback
---

Before carrying a builder handoff's LAUNCH line into a bead, check the script path: tools/gpu-run starts only
router/ or eval/ scripts committed before the step (env facts knew it; my REVIEW still ordered scripts/fpxu_batch.py).
A move into router/ costs one builder step (the launch can only come a step later), so order move + smoke first.
**Why:** the router window had 3 steps left; one went to the move.
**How to apply:** rg the launch line for its script path; if not router/ or eval/, spec move + foreground smoke
(short seconds, rows to a separate file) and the launch for the next step; also say what must not be edited while
the job runs (modules imported per board).
Also the form: gpu-run takes `uv run python <path.py>` only, never `-m pkg.mod` (a module's usage line often shows
-m; PLAN c20261020-083039, regions_fast.py, and pcb-662x's spec said "router/ or scripts/" — corrected in its notes).
When the main line's step can't launch (share due), have it write the bare line to a LAUNCH.txt the side step runs.
Repeat (REVIEW c20261020-174018 accepted pcb-aac2's LAUNCH.txt with `-m router.fr_keepout.budget_fast`; gpu-run refused,
the builder relaunched with the path): at the REVIEW that accepts a LAUNCH.txt, rg it for ` -m ` and fix it in the notes.

A submit rule must use program.md's words: the fast loop submits when a change "fixes" (closes) a target. Targets far
from clean (45 open) can't be fixed by a small change, so add the closest boards (v25 rows: over 97% joined with 0
errors, or fully joined with 1-5 errors) before the data, and fix the rule (0 open after the fallback, no more errors,
repeated by a second route a side). Related: [[review-compare-counts-from-same-stage-field]].
