---
name: review-release-needs-reader-code-beyond-approved-patch
description: REVIEW where a read-only inventory finds an approved evaluator release needs more eval/ code (readers) than the patch the human approved by checksum
metadata:
  type: feedback
---
Rule (2026-10-14, REVIEW c20261014-135129, e8 track-width): split the ruling. Plumbing that only makes the
approved files reach the scorer (copy rule/necks files beside the scored input) is COVERED by the yes when the
request's own words promise that effect, the cited plan already listed eval/ successor tools, and no number under
the release exists yet. Anything changing what the scorer computes, or a PROTOCOL/guard edit, comes back to me.
Labels via a scoreboard tree rule, not an eval/ edit (place-v2 precedent).
**Why:** a strict "new release" reading would cost a waiting cycle chain (the e8 yes took 67 cycles); a silent
broad reading would put unseen scorer code under the human's version name.
**How to apply:** conditions = scorer files byte-equal to the release commit, every new byte pinned in
test_p1_release, manifests unchanged, controls before any run counts; tell the human with a no-answer-needed
[human] line that names the veto words and what a "no" does. Related: [[review-release-request]].
