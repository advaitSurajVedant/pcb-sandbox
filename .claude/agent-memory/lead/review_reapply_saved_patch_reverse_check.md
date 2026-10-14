---
name: review-reapply-saved-patch-reverse-check
description: REVIEW of a step that re-applied a saved patch (after a take-back): prove it landed whole with git apply --reverse --check, then run the HEAD guard alone
metadata:
  type: feedback
---
A re-apply of a saved patch is verified in 3 calls, not by reading the diff: `git apply --reverse --check <patch>`
at HEAD (passes = the commit holds it whole), `git show <commit> -- <the one extra file>` for the ruled edit, then
the HEAD-reading guard test file alone via tools/q (red in the step by design, green after the driver's commit).
Also `git apply --check` the next human-facing patch: a mode warning (tools/holdout 100755 vs patch 100644, 2026-10-14)
belongs in the request text.

**Why:** S7a (2026-10-14) was taken back once; on the re-apply these checks closed the review in about 15 calls.
**How to apply:** any REVIEW after an ordered "apply saved patch X"; see [[review-apply-taken-back-on-head-reading-test]].
