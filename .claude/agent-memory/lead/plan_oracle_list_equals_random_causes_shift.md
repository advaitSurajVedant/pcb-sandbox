---
name: plan-oracle-list-equals-random-causes-shift
description: Perfect-label diagnose where oracle arm ties the random arm and opens move between autopsy causes (E199) — stop that use; next oracle test changes WHERE not WHICH; use existing runs as control
metadata:
  type: feedback
---
E199 (10-29): perfect via-need list (which connections need a via) given to the via-free plan cut via-cause opens on 0/3 boards; oracle never beat a random list of the same size (PSLab via 28/22/21 oracle/control/random; Aleste via 142/180/138 but wires 96->117, free 26->43, totals 302/302/316). Opens move between causes on a capacity-bound board, so a per-connection "which" label can't help there.

**Why:** a cause count dropping is not a gain if the total stays flat; the random arm is what exposes it.
**How to apply:** in every oracle diagnose, gate on (a) the target cause AND total opens, (b) oracle beats random. When "which" fails, test "where" (designer via sites, E204) before any model. Under E191 noise (spread 1-49), use the champion's existing runs (e14 r1/r2 + E191 repeats) as the control band (min..max) instead of spending a new control arm. Related: [[plan-learn-test-use-with-oracle-labels-first]].
