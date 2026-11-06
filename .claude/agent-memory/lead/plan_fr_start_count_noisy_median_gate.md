---
name: plan-fr-start-count-noisy-median-gate
description: Freerouting's start (unrouted) count on one window DSN varies run to run (E389 s3 PSLab w2 7 vs 10 same input); one-run identity gates are noise
metadata:
  type: project
---
E389 step 3 (11-05): identity gate read 7/12 in s1, 5/11 in s3; the same PSLab w2 input gave FR start 7 then 10. Reruns also overwrote the window json, so the earlier number was lost. Leftover cause: a wire end 21 um off another wire's body (T-joint with no shared vertex; KiCad connects, DSN does not).

**Why:** a gate on one FR read can pass or fail on spread alone, and overwritten files hide which run gave the number.
**How to apply:** spec any FR start-count gate as median of 3 runs per item, each run in its own file. Related: [[plan-fr-pad-centre-snap]].
