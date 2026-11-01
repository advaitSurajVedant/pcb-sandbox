---
name: plan_split_violations_not_deletions
description: E305 built on a split of legalize's DELETIONS (36/53 same net) and was false at step 1: round-0 VIOLATIONS were 0 same-net, all 126 shorts FR other-net on lane copper; same-net deletions were dangling followers
metadata:
  type: project
---
E305 (10-31): I read "36 of 53 deleted FR wires on a lane are the lane's own net" as legalize's same-net rule being wrong. Builder step 1: legalize round 0 flags 0 same-net overlaps; all 126 shorts are FR wires of other nets on lane copper (68 violations); the 36 same-net deletions are track_dangling clean-up after those went. Hypothesis false, 1 of 2 steps used. The same STATUS line already said other-net deletions on a lane were 13 trimmed vs 4 fixed, the real lead.

**Why:** deletions are effects (a clean-up cascade); the violations of the first DRC round are the causes. Counting effects names the wrong rule.
**How to apply:** before speccing a fix for a stage that deletes copper, ask for its first-round violation kinds by pair (who clashes with whom), not the deletion list. Next on karabas: E306 splits the 68 clashes by lane copper in board.dsn vs not (E295 TIGHT was on, 24/24 lanes in dsn). Related: [[plan_fixed_copper_stripped_by_own_legalize]], [[plan_fr_ignores_fixed_copper_start_at_pad]], [[plan_stage_blame_check_opens_at_prior_snapshot]].
