---
name: plan-gated-bead-respec-on-nogo
description: Next-step bead written "only if s1 GO" becomes READY when s1 closes NO-GO (E485 s1 → pcb-cif0e); respec it at PLAN, insert the fix step, rechain
metadata:
  type: feedback
---
A builder bead chained "only if step 1 GO" turns ready the moment step 1 closes, even on NO-GO (E485 s1, 11-09). Respec it the same PLAN as the fix step, add a new bead for the old content, rechain the launch bead (`bd dep add <later> <earlier>`), extend budget once with the reason.

**Why:** a ready bead with a dead condition idles a builder step or gets done anyway.
**How to apply:** E485 s1 NO-GO was path (single-wire old route over pad rows), not pitch → s2 corridor search with designer-centreline control rows through the SAME tools; crosser-room bar measured on packed plain copper dropped (same as [[plan-paper-gate-on-plain-crossers]]).
