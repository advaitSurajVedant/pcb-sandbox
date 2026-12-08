---
name: plan-referee-bead-block-on-pending-check
description: When a follow-up check must land before a Referee word (E599 pick check on 6 boards), block the Referee bead on it; don't invent words like GAIN-PENDING
metadata:
  type: feedback
---
A Referee bead deferred to a clock time will record a verdict before a later builder check runs. That ends the experiment and orphans the check. Words outside the registered set (GAIN-PENDING-PICK) may be refused by lab.py.
**Why:** E599 12-08: the pick-order check found 6 of 21 record-clean boards whose own pick was not verified. The first fix (a note plus a new word) was caught in review.
**How to apply:** use `bd dep add <referee> <check>` and rewrite the Referee description, not the notes. A single-run check needs a branch: same layout sha means the record stands; a new layout needs 3 runs.
