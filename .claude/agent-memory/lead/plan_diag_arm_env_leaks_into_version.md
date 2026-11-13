---
name: plan-diag-arm-env-leaks-into-version
description: A version built "same mechanism as the diag arm" inherits that arm's launcher env (E526 arms ran necks=scoped, necks ruled illegal E528) — pin "flag only" and env diff in the version map
metadata:
  type: feedback
---
When a diagnose arm wins and the next step builds a version "the same way as the arm's launcher", check what else that launcher set. E526's notrunk arm and its base both ran PCB_NECK_WALLED=scoped; E528 had just ruled necks illegal (pwm +3 clearance, mppt loses clean). Without a note, v70 would carry necks and fail the Referee's DRC/clean gate for a reason unrelated to trunks.

**Why:** same family as E527 (harness env kept a dropped setting). Builder copies the launcher.
**How to apply:** in the version bead write "v<n> = parent + <flag> ONLY", name the settings the arm had that must not ride along, and require the env diff v parent's version map in the map. Also pre-register the "gain + a canary loses clean" branch (per-board flag, not stop) before scoring, and say if an arm is deterministic (one replicate). In bead notes about a cause, give the counter-branch too, never "likely X". See [[plan-harness-env-carries-dropped-setting]].
