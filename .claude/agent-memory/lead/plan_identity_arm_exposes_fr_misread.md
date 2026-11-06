---
name: plan-identity-arm-exposes-fr-misread
description: E391 identity arm (nothing lifted) still started FR with 12-44 opens; window harness failures since E385 trace to FR misreading handed copper, not the clip edge
metadata:
  type: project
---
E391 s1 (11-05): clipped window with nothing lifted → FR start 12-44 unrouted, 61 new marks (pin 34), clean 1/12; the "keep cut nets connected" arm was worse (177). Same root as E385 s5 (T-joints, zero-length stubs, big nets; whole-board FR start 111 vs KiCad on Aleste).
**Why:** four window exps (E385, E387, E390, E391) fixed clip-edge geometry while the false opens came from FR's read of any copper we hand it; core trunk handoffs (E216/E322/E329) share it.
**How to apply:** for any FR handoff, the identity arm (hand over, change nothing) must show start 0 before testing a change; fix the copper normalizer once in router/ and reuse it (E391 s2, E392). Related: [[plan-window-blocker-is-fr-dsn-read]], [[plan_fixed_copper_lesson_repeated_e216_e322]].
