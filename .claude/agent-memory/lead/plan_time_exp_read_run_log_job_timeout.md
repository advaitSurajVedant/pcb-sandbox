---
name: plan-time-exp-read-run-log-job-timeout
description: Time experiment read → per-stage opens+seconds AND run.log line 3 job_timeout_s/fr_final; E102 lost because saved time went to another dead stage while Freerouting was the one clock-cut
metadata:
  type: feedback
---
When a time experiment's job ends (E102, 10-25), print per-stage opens + stage_s per arm from summary.json, then read
the router's run.log JSON line (job_timeout_s, freerouting_cap_s, fr_final.unrouted, retry "skipped: time").
**Why:** E102 (stop repair stages on no progress) lost 74 vs 63 on Aleste: the stages after Freerouting connected 10 of
73 in 1590 s in both arms, so moving time between them is pointless; Freerouting itself was cut by job_timeout_s 3342 of
4956 with 93 unrouted. Karabas's 23 vs 30 came from the import (noise), not the change.
**How to apply:** the next time lever goes to the stage that still connects (Freerouting, E105), and its step 1 checks
the stored FR log for progress at the clock (flat = stop at step 1). Judge karabas-like controls by the import count
first — import differs run to run by ~7. Related: [[plan-stage-table-find-loss-stage-by-copper-drop]].
E105 (10-25): FR +565 s gave 93→80 unrouted, Aleste 54 (bar 50) — but a spec'd "reroute only on time after the
reserve" still let reroute eat 534 s for 0 (fallback stopped "time", pour timeout). Check each stage's stage_s against
the reserve it was meant to leave; the leak is the next exp (E108: skip reroute >600 s, time to FR).
