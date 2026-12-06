---
name: plan-stale-time-switch-kills-vias
description: E578 hand bisect found a v5 time-saving switch (NO_FANOUT, 300 s cap era) alone removes all vias on a 2-layer board → E579; check old time switches after the time plan
metadata:
  type: project
---
E578 (12-05): Freerouting by hand on epapercard, 4 runs bisecting v74's switches: `--router.fanout.enabled=false`
alone → 0 vias, 26 unrouted v plain 50 vias, 5 unrouted. NO_FANOUT was set in v5 to fit the 300 s cap; the time
plan (8.2) removed that cap but the switch stayed. E004 (the original) had no lesson. Opened E579 (layers, D012).

**Why:** settings justified by an old constraint outlive it; "exp similar" only found E004 by words.
**How to apply:** when a cause looks like "router's own choice", bisect our switches by hand first (cheap, ~1.5 min/run
on small boards); list switches whose comment cites the old 300 s cap and test them once each.
The builder's "2-layer" trigger was untested (scored boards get 59-426 vias with fanout off) → pre-register EPAPER-ONLY.
