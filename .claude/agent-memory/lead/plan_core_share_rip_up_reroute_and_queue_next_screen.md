---
name: plan-core-share-rip-up-reroute-and-queue-next-screen
description: PLAN when a core's hand-off pass bought clean boards with share (drops whole lane sets) — spec rip-up and re-route inside the core, core-only gate, register on made up + none lost, next screen in the read step
metadata:
  type: feedback
---
Bundle core step 5 freed boxed-in pads by dropping every lane on the free path to Freerouting (share 81% → 66%). Step 6 spec (PLAN c20261023-044713-c1): drop the lanes nearest the stuck pad one at a time (at most 3), route the stuck connection in the core, re-route the dropped ones round it; only failures go to Freerouting.
**Why:** share and clean boards pulled against each other; a narrower fix keeps the clean boards and wins back the drops.
**How to apply:** (a) a --core-only run on the run boards first, stop if made does not rise (saves the 600 s end-to-end calls); (b) end to end only on the boards the pass acts on, where the core-only output is unchanged elsewhere; (c) register the next version on "none lost and made > previous", not on the full milestone bar, since the Referee's screen reads the bar over all boards; (d) put a note on the screening bead: launch the next version's screen in the same step that writes the running version's read. See [[review-core-registered-below-share-bar]].
