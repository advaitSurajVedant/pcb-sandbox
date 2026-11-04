---
name: plan_champion_launch_missing_pass
description: Same router left 10 vs 19-31 open because the scored champion's launch never set PCB_E190 (end-of-run pass); a version with it (v57) had been stopped on a one-run side bar — re-check stopped "safe but weak" versions as champions
metadata:
  type: project
---
E324 (11-03): arm A (PCB_E190=1 PCB_WITH_RULES=1) PSLab 10,10, 120ch 10,11; arm B (scored v40 launch, no E190) 31,19 and 23,29. v57 (v40 + E190 pass, width fix) was scored once in E208 (46 clean = v40, opens 118 vs 175/280) and stopped as no-gain only because free opens missed a 35 bar.

**Why:** an experiment's own bar can bury a version that is better on the lexicographic order (same clean, fewer opens); the champion then runs without a pass every later control arm uses.
**How to apply:** when control arms and the scored champion disagree, diff their launch env first; when a stopped version kept every clean board and cut opens, open a 3-run champion check (E327) rather than a new fix. Also: the core bet's opens are Aleste-only (E326: 11 of 97 other opens on bundle nets). See [[plan_unexplained_gap_after_load_ruled_out]].
Repeat 11-03 22:31: E328's job launched its added Aleste T/C arms without PCB_E190 (the full runs it compares to had it). So every launch bead says "rg the launcher for PCB_E190=1 before gpu-run"; a missed arm is flagged, rerun only if the verdict hinges on it.
