---
name: plan-join-fail-check-siblings-stripped
description: Replace-in-place NO-GO where joins fail at walled lane ends — check whether the script stripped one wire at a time while sibling wires kept old copper (E257 s3, 46/65 hop fails)
metadata:
  type: feedback
---
Before stopping a "replace the wire after the router" test on failed joins, read the strip line of the script: E257 s3
(scripts/e257_replace.py l.219) stripped only laid + current follower, so the bundle's other followers kept their v40
copper and lanes were cut on the full v40 board; 46 of 65 followers failed a hop at "walled lane ends".

**Why:** the walls may be the bundle's own old wires, a design flaw of the test, not lack of room (s1 ceiling: room for
809-1003 mm of copies).

**How to apply:** extend once (+2) with part A = blocker count by owner (own siblings / other nets / pads) and a stop
line, part B = whole-bundle strip + lay outward + accept by the real counter. Related: [[plan-join-spec-simplified-check-impl-before-stop]].
