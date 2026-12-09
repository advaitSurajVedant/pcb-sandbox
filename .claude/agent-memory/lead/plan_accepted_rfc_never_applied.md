---
name: plan-accepted-rfc-never-applied
description: A measure bug "found" by a diag (E605 autopsy plane names, 12-08) was an accepted RFC (10-26) applied then lost in the 8.5 rewrite; check old RFCs first and probe the closed lever on the new router with a same-job control
metadata:
  type: feedback
---
Before planning around a measurement bug a diagnose finds, `rg` comms/rfc/ for it: E605 (12-08) re-found the autopsy's
plane-layer name mismatch (ours In1/In2 v designer Inner1/Inner2 -> 0.0 mm) that the 10-26 RFC asked to fix by stack
position and the owner accepted; it was applied (1a5894820) but the pcb 8.5 rewrite (c2e5370ec) dropped it, so plane numbers read 0 since 11-14 and nobody noticed. Check `git log -S` for a lost fix.
**Why:** a rename fix (In<n> -> Inner<n>) can mis-pair layers (designer file order Inner2, Inner1); and a closed lever
(E143 planes closed, v40: plane wire 580->12 mm but +3 opens) may behave differently on today's router.
**How to apply:** append a lead note to the new RFC pointing at the accepted one; read the measure with the builder's
script until fixed; re-test a closed lever only as EXTRA rows with a same-job plain control and a switch-reach proof
(E604 rows 15-16), branches set before the job.
