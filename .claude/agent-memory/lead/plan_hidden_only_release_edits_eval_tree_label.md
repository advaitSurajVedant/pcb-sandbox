---
name: plan-hidden-only-release-edits-eval-tree-label
description: PLAN ordering a hidden-test-only release (h3) while suite jobs still run — an eval/holdout.py edit changes the eval/ tree publish.status compares, so order suite launches first and make "post-release suite runs still label e9" an acceptance check
metadata:
  type: feedback
---

eval/baselines/publish.py status() labels a run with its evaluator only if `git diff <release> <run eval_commit> -- eval`
is empty apart from eval/VERSION and eval/RELEASES. A hidden-test-only release (h1/h2/h3) edits eval/holdout*.py, so
every suite job launched from a later commit would publish "informational" unless the label rule (or the Referee's
e9_tree_rule.py) treats hidden-test-only files as outside the scorer.

**Why:** PLAN c20261015-162940: the human chose A (fix the hidden test first) while place run 3 ran and pcb-u99l's
screen jobs were due; a careless order would have made those screens unofficial.

**How to apply:** in the release spec, (1) launch any due suite job from HEAD before the eval/ edit (gpu-run uses the
committed tree), (2) acceptance: a suite run from a post-release commit still publishes as the scoring release (test),
(3) if that needs more than the hidden-test file, its tests and the label rule's list of hidden-only files, stop and
report. Also fix the promotion rule before the run when the human's tool decides on a different measure than
program.md (here: tool yes AND hidden clean count not below the champion's). See [[plan-preapproved-release-still-needs-version-bump]]
(h-releases don't bump eval/VERSION; e-releases do).
REVIEW c20261015-162940: eval/tests/test_p1_release.py pins every eval/ file's blob, so an h-release also changes its
pins for the edited files; ruled acceptable if that file's diff is exactly those pin lines and the hidden-only list
names it too (ruling in the bead, not only the review).
