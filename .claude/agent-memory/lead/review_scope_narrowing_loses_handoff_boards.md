---
name: review-scope-narrowing-loses-handoff-boards
description: REVIEW of a step that raised a share but lost boards at a later stage → git show the diff for a narrowed input list (todo/members) before calling the loss a new cause
metadata:
  type: feedback
---
When a builder step raises one number (core share) and loses boards at a LATER stage (the Freerouting hand-off),
first `git show <commit> -- <file> | rg '^[-+].*(todo|member|<check name>)'`: a list comprehension narrowed in the
same change often drops a guard for the items the later stage gets.

**Why:** bcvs step 6 (dabc4b07, 2026-10-23): share 66% → 82% but NRC2016 and ThinkerShield lost; the diff showed
frees_room's todo cut from "every connection without a lane" to "bundle members only", so handed-off wires (IORef at
TV1.5) were no longer checked for an exit. One rg call, named the step-7 lever.

**How to apply:** in REVIEW, label the read "lead's read (informational)" in the ledger's next cell and advise it as
the next step's first change; PLAN decides. Related: [[review-core-registered-below-share-bar]].
PLAN follow-up (c20261023-053426-c1, step 7): restore the wide list for the guard, keep the new behaviour for the
narrowed set; PART 1 from stored folders also checks a deadline guard that skips the pass; size e2e calls by stored
total_s per board (ThinkerShield 522 s with a 3 s core: Freerouting time, so one board per call).
