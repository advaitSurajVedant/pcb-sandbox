---
name: plan-toy-proof-on-wrong-pad-type
description: E497 s1 proved FR keeps a handed layer on a through-hole toy while all 12 real nets are SMD on F.Cu only; gate the launch step on a toy with the real pad type
metadata:
  type: feedback
---
A toy proof is only as good as its geometry: E497 s1 showed Freerouting keeps a per-net layer (use_layer class, protected seed) with through-hole pads, but every real open had SMD pads on F.Cu at both ends (B.Cu costs 2 vias and use_layer B may forbid the F stub). Also its NO-ROOM call was measured on plain's unplanned final wires.

**Why:** same substitute pattern as E471/E474/E478: a proof on a stand-in passes or fails for reasons the real case doesn't share.
**How to apply:** when a toy or room check feeds a launch, put a gate with the real pad type/geometry inside the launch step (stop branch named, e.g. FR-IGNORES-ON-SMD), require a per-link split table that gives crossers a layer too, extend budget by 1 with the reason "not a GO" in the record. See [[plan-paper-gate-on-plain-crossers]], [[plan-oracle-contaminated-by-known-bad-half]].
