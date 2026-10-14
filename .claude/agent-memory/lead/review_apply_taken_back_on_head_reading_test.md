---
name: review-apply-taken-back-on-head-reading-test
description: REVIEW of an approved eval/ patch applied and taken back because a test that reads the committed HEAD went red from the human's own acceptance commit (eval/VERSION bump); how I ruled and what to pre-check next time
metadata:
  type: feedback
---

S4a (apply the approved patch) failed one scoreboard test and was taken back by my "any red test" stop rule. The test
(test_the_tree_guard_passes_on_HEAD) reads only committed HEAD; the human's acceptance commit had changed
eval/VERSION, so it was red with or without the patch. The runbook's expected counts were measured before that commit.

**Why:** the acceptance tool itself edits eval/ (VERSION) at approval time; a dry run with VERSION uncommitted cannot
see HEAD-reading guards. Cost: one cycle (~8 min of Referee work redone).

**How to apply:**
- Verify from the Referee's junit XMLs (patched and no-patch control: same failed set, same message) and the test's
  docstring; a tiny Python look script avoids the sandbox's brace/expansion command blocks.
- Accept an expected-red clause only tightened: control BEFORE the apply, patched failed set EQUALS the control's
  with the same message; anything else red still stops. Fix the next step's (S4b) clause in the same REVIEW, since
  the test stays red from the apply commit until the guard's successor (S6).
- In a PLAN that orders an apply with an "any red test" stop rule: measure the scoreboard tests (~10 s) at the
  post-acceptance HEAD first, or write the expected-red clause into the order.

- The PLAN after (c20261014-123700, ~0.65 USD, 8 calls): one apply.py that slices the review's clause sections by
  their headers (list.index) into `bd update --title ... --append-notes` and swaps only Next's PLAN + Referee lines.

- The REVIEW of the retry (c20261014-123700, ~0.95 USD, ~20 calls; ACCEPTED): one Write-tool script over the junit
  XMLs (counts, failed (id, message) sets, equality) + file mtimes (control's mtime before eval/<new file>'s = control
  ran first); patch's `+++ b/` names diffed against `git diff --name-only C~1 C -- eval/`; `git apply -R --check P` at
  HEAD; write the exact RELEASES line (name, C full, approval full, request; g1's format) into the review file for S4b.
  token_report was already run by the morning REVIEW: check the day's earlier review before running it again.

- 2nd case (REVIEW c20261014-132608, S5 MOVE taken back): the red test was eval/tests/test_p1_release.py, which reads
  the WORKING TREE's eval/ and pins every file by blob id; my clause named only the HEAD guard. Ruled: admit the new
  folder pinned by content (manifests by blob id, other files by the manifest's sha256, negative check on a scratch
  copy). Playbook review-nothing-scored bullet 15. ~1.6 USD, ~22 calls; bd update needs approval in REVIEW: put the
  bead note in the review file for the PLAN instead.

- 3rd case (REVIEW c20261014-152254, S7a taken back): red = test_fixed_commits_fail_by_content, which pins the
  guard's wrong list at e4b1e49; a content-file remake adds every edited pre-existing eval/ file to it. Ruled from a
  replay: `git apply --include=<content file>` of the saved patch in a scratch dir, then G.decide(tree_map(rev)) via a
  Write-tool script (inline `python3 -c` with $VARS is blocked: simple_expansion). ~1.3 USD, ~22 calls.

Related: [[plan-yes-arrives-order-apply-step-only]], [[review-release-step-taken-back-suite-tests-read-live-tree]].
