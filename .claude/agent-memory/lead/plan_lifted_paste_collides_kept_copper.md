---
name: plan-lifted-paste-collides-kept-copper
description: E401 s1 - identity put-back whole 9/9 but lifted re-route 0/12 clean; FR copper shorts kept copper in ~30/36 runs; diagnose whose copper before a fix
metadata:
  type: project
---
Identity put-back of a clipped window passing does not mean a lifted re-route passes: E401 s1 (11-06) 0 of 12 v63 worst squares came back whole with no new DRC; new FR copper shorted/crossed kept copper in ~30 of 36 runs, and PSLab section scores fell .76-.85 to .11-.17 in every run.
**Why:** identity pastes nothing new, so it never tests whether the clipped DSN shows FR the copper it must avoid.
**How to apply:** for window/section loops gate on a lifted arm, and sort new DRC hits by whose copper (outside clip, fixed in DSN, old copper not removed, FR outside box) before speccing a fix (E401 s2). See [[plan-gate-on-end-result-not-tool-count]].
