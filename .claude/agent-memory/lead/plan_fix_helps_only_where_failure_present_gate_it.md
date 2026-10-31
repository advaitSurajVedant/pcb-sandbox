---
name: plan-fix-helps-only-where-failure-present-gate-it
description: A fix that removes a failure (lanes vs bus weave) hurt the board without that failure (E279 karabas -88% weave, srambo worse) → gate it on the failure measured in a cheap baseline run, then full-board test (E284)
metadata:
  type: feedback
---
When a fix wins on one board and loses on another, check whether the losing board had the failure at all before blaming the fix.
E279 lanes (bundle-only boards): karabas-nano span weave 104 -> 12 mm, kept 866 -> 944 mm; srambo, where Freerouting alone weaves only 8 mm, went 8 -> 25 mm and kept 797 -> 644 mm.

**Why:** a constraint laid where nothing was wrong only removes the router's freedom; "lay all" averaged a real gain with a pure cost, and 5 steps went by without a full-board test.

**How to apply:** spec the next experiment as gate + same fix: measure the failure per unit (bundle) in a cheap off run, apply the fix only above a threshold, arms off/all/gated, on the full board, one denominator. Related: [[plan-region-gain-never-board-tested]], [[plan-weave-is-same-part-neighbours-not-crossings]].
