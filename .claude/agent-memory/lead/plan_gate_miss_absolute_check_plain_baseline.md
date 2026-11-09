---
name: plan-gate-miss-absolute-check-plain-baseline
description: Dry-fit gate missed one absolute mm bar by a little and no written fail branch fired (E475 s1 76 vs 80) → read plain router's mm on the same bundles before stop/go
metadata:
  type: feedback
---
When a dry fit misses a pre-set absolute bar by a few percent but none of the written fail branches fires, measure the plain router on the same bundles (autopsy.py bundles --routed on the parent's run, --json) before deciding.
E475 s1 (11-09): RN5-U6 76.0 vs bar 80; plain v64 c3 kept 46.1/31.5 on J5-RN5/RN5-U6 → about 2x plain → go to router step, but only for the bundles that beat plain (U1-U2 14 and J6-U2 19 were below plain 28.9/37.2, so left to Freerouting).
**Why:** an arbitrary bar can stop an idea that doubles the baseline; equally the miss must be stated honestly (not "pass") to the owner.
**How to apply:** pull the plain numbers, scope the version to the bundles that beat plain, extend budget with the reason, STATUS says "not a pass" and why we go on. See [[plan-stop-rule-trigger-vs-reason]].
