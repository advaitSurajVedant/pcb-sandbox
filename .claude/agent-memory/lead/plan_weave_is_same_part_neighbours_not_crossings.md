---
name: plan-weave-is-same-part-neighbours-not-crossings
description: E277 part A - bus weave (a3) on karabas is between neighbouring bundles of one part (J5-RN5 vs J5-RN4 305/601 mm), only 3 mm at crossing chords; under-pass stopped, E278 laned ribbon
metadata:
  type: project
---
Bus weave (another bundle's wire between two wires of one bundle) is not at forced crossings: E277 part A found 3 of 601 mm on karabas-nano at bundle pairs whose chords cross (srambo 4/30). 305 mm is J5-RN5 vs J5-RN4, two bundles leaving one connector row. The 1-step Part A stop line saved 2 build steps.

**Why:** our bundle definition splits one connector row into separate bundles by far-end part, so each is planned alone and Freerouting interleaves them.

**How to apply:** before a fix for a named excess class, spec a no-code Part A that splits it by where it sits (pair type, crossing or not) with a "< half there = stop" line. Next core exp E278 merges same-part neighbours into one laned group; E214's middle trunks laid 59/87 karabas wires, so reuse that code. See [[plan-straight-ribbon-blocked-by-pads-standin-works]].
