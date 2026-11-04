---
name: plan-hardcoded-stage-clock-caps-slow-arm
description: E356 SW1 — I moved a time gate to "<= 600 s/board" but the lay had a hard-coded 240 s clock; slow arm laid 1 of 57 Aleste groups. grep the stage's own clock before speccing a slower arm.
metadata:
  type: feedback
---
Before speccing a slower arm (finer grid, more search) or loosening a time gate, grep the stage for its own hard clock (`time.time() - T0 >`, `deadline=`): E356 SW1 on 34 boards hit lane_ribbon_lay.py's fixed 240 s check (Aleste 1/57 groups laid, KiCad-Lib 3/33; even SR lost 19/57), so my 600 s gate was meaningless. Also check rows' `unlaid['time']` before reading coverage.
**Why:** an inner clock silently turns a quality arm into a speed arm; the outer --cap 1500 was not the binding one.
**How to apply:** at PLAN, any spec that changes speed or time: rg the clock in the stage code and name it in the spec; the read must report time-unlaid counts per arm. Related [[plan-ratio-time-gate-on-tiny-base]].
