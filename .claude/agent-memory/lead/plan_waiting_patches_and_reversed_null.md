---
name: plan-waiting-patches-and-reversed-null
description: PLAN with no human letter, where a Referee release step edits files that two patches waiting for the human's yes also edit, and where the builder's measure is one I had cut as a predicted null; hunk-header check, apply-check guard, gain-room arithmetic for "no method step"
metadata:
  type: feedback
---

Before a Referee step that edits eval/ goes first in the queue, list the hunks of every patch that waits for the
human's yes and compare them with the step's edit list; and before repeating "predicted null" from my last PLAN,
ask whether it was a reading or an inference.

**Why:** PLAN c20261011-203337. pcb-g10x (place-v2 release step 1) edits eval/PROTOCOL.md section 11 and
eval/tests/test_p1_release.py. The h2 patch's one PROTOCOL.md hunk carries section 11's heading line as context, and
the g1 patch (runs/referee/compare-A/compare-A.patch) edits the release test's docstring and body. A retitled
heading or a touched docstring would have made a patch the human said yes to fail at its content step, and a rebuilt
patch has another sha256 than the one shown. Nobody had looked: the three beads were written in three different
PLANs. For the builder I had cut "run the search on the open pool boards" because the human's placement leaves 17 of
22 router-bound; but the search picks placements by the router's result and was never run there.

**How to apply:**
- One call: `rg -n '^(\+\+\+) |^@@' <patch>` for every waiting patch (comms/rfc/*.patch and the scratch trees the
  requests name), then `rg -n '^## ' eval/PROTOCOL.md | tail` to see which section a hunk's context reaches.
- Guard by note on the step's bead (--append-notes through subprocess list args): which lines to leave byte for
  byte, an apply check in a temp copy before the copy into eval/, PATCH ONLY on failure, "do not rebuild a patch".
- "No method step" needs arithmetic, not a slogan: (1 - mean T2) x boards = all the T2 left on the suite
  (.002043 x 34 = .07), under rule 3's .10; clean 22 of a possible 23, under rule 2's two boards.
- A measure cut as a null gets its word and threshold with the base rate beside it (2 of 22 boards flipped between
  two routes of the same placement, so a threshold of 3 is a lean).
- Cost: $2.0 of $4, 14 calls (six files in one Write message, then one apply.py run). The STATUS cut (pcb-n3i8)
  was left out: a rushed cut of the page every role reads is worse than a late one; give it a PLAN of its own.
- See [[plan-decide-hidden-way-and-router-bound-measure]], [[review-path-patch-request-and-time-measure]].
