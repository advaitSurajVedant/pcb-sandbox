---
name: plan-fix-rejects-identical-check-never-fired
description: When a fix leaves the same rejects with identical geometry (E111: 13 rejects, same segs/gaps), its check never met them; read the reject dump's fields yourself before accepting the builder's "likely" part
metadata:
  type: feedback
---
A fix that "acted" (E111 jogged 16, shrunk 11, skipped 40 moves) but left the SAME rejects with identical segments and gaps means its check never touched those rejects: it guards the wrong object.

**Why:** E111 checked shifted segments against vias already on the board; runs/builder/e111/rejects.json showed via_net == this_net in all 13 (the via cut belongs to the net being freed), a pattern the builder's handoff missed (it guessed "pad-end legs, 8 of 13, not verified").

**How to apply:** at the stop, print the reject dump (one python call, 13 rows) and look for a field equal across all rows; spec the follow-up as tag-then-check in one step (dump which object moves into the conflict, then check that object under a default-off switch, rerun the same script), budget 2. Follows [[plan-guarded-step-was-noop-dump-rejects-diagnose]] (E110). E117 10-25.
