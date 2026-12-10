---
name: plan-second-tool-fails-known-path
description: When a re-lay control fails on nets that already have a legal stored path (E614 FR 27/60 after grid E612), extend once for a harness-vs-search cause check, don't stop on the pre-set GATE-FAIL branch
metadata:
  type: feedback
---
A control gate that fails on nets with a known legal stored path says the tool or its input is wrong, not the board (E614: Freerouting gridless re-found 27 of 60 one-layer nets; E612 grid tool failed the same way). The pre-set "GATE-FAIL -> stop" branch lived only in STATUS/handoff, not the stored check, so extending broke nothing.

**Why:** stopping would leave D012 with no experiment and write a false "no room" lesson (as E611 did).
**How to apply:** extend once; one offline step: per-net class/width v harness, harness input v pipeline wrapper input, own path back unfixed, where opens stop, same reads on found nets as base rate; words HARNESS-STRICTER / SEARCH-FAILS / MIXED. Check whether new DRC marks (P8000 solder_mask_bridge) already exist on stored copper. Related: [[plan-tool-control-fault-cause-all-legs]].
