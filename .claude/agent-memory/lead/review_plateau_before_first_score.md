---
name: review-plateau-before-first-score
description: REVIEW where a line hits its 6-step plateau before any version has a score under the current release — note, not park, with a check and a park condition
metadata:
  type: feedback
---
When a line reaches its plateau window before its first version can be scored (e.g. group routing, 2026-10-15,
no e9 score yet), write the plateau note rather than park, if the line is the human's newest plan:
cluster from the newest scores that exist (older release, say so), the immediate blocker from the last step,
a check that names which coming Referee table confirms the cluster (re-aim at the PLAN if it doesn't), and a
park condition plus reopen condition for the new window.
**Why:** program.md allows note-or-park; parking a fresh human-approved line before its first version wastes it,
but an open-ended window would never end.
**How to apply:** table cell "PLATEAU at 6 of 6 ... new window 0 of 6 from the next step"; History line; note ≤ 5 lines.
2nd use (placement side line, REVIEW c20261015-040054): same note-not-park; the targets had been picked "nearly
clean" from one-off routes and one 300 s route flips by one open, so the note makes the next block read targets from
the Referee's newest rows or route them twice a side first; the share (2 in 8) lets the active line's window go first.
3rd use (placement, PLAN c20261016-183423): window full while a version's screen was pending; REVIEW had written
"gate due, not decided, waits for the screen", which would have let a 7th step run with no cluster. The rule counts
steps, so write the cluster at once (from the Referee's newest row + the builder's stored per-board table, labelled),
not parked, "a confirmed gain restarts the window", new window from the next step, park condition + reopen condition.
4th use (grouping model, REVIEW c20261016-200953): gate step closed with nothing registered and 4 steps showed the
lever inert (bundles held no opens). Still note-not-park (the human's newest ask), but aim the new window at the
UNTRIED half of the human's ask and make the park condition fire at the window's FIRST step (PART 1 finds no target
or its fast loop changes nothing), not at 6 of 6. A reopen condition that the current data already meets (the loose
rule groups "hold" opens) is no reopen condition: tie it to a measured bar (recall/precision).
Related: [[plan_rescope_method_to_routable_form_and_routes_outlast_steps]].
