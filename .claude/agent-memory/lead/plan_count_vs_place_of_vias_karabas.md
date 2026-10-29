---
name: plan_count_vs_place_of_vias_karabas
description: E205 cheaper via raised karabas vias past designer (593 vs 555) w/o cutting wire-blocked opens; FR global dir cost pushes layers away from designer → test via PLACE (E207), not count; exp extended twice can't carry next step → move it into the follow-on exp
metadata:
  type: feedback
---
A via-COUNT lever (cheaper via) that reaches the designer's count without moving the target cause means count isn't it; test where the vias sit (designer sites, E204 machinery) instead of the announced "cheaper via alone" arm.
**Why:** E205 (10-29) karabas: A via 25+dir 10 → 593 vias, opens 23 (wires 15) vs v40 22 (14.7); B 20 (16.5). Freerouting 2.4.1 has one global against-direction cost; dir 10 made F.Cu 80% horizontal vs designer 45%. Same-arm spread 10 (28 vs 18), so 2 runs can't show a 25% cut.
**How to apply:** before announcing a follow-up arm, ask whether the failed arm already covered its effect. When an experiment has used its one extension (E204 +1 twice), stop it with a lesson and carry its pending step as step 1 of the follow-on experiment (E206 Aleste arms). Bash hook refuses $VAR in commands: create beads in separate calls, read ids with bd list. [[plan_oracle_sites_go_where_labels_failed]]
