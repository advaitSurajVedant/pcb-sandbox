---
name: plan-noise-diagnose-labels-and-strong-baseline-bar
description: E191 showed one-run open counts are noise (repeat spread 1-49 vs via-cost gap); diagnose job ended 1 h+ before its deferred read; a fixed "+0.10 over baseline" bar is near-impossible where the baseline is already 0.84 (Aleste crossing count)
metadata:
  type: feedback
---
Repeat runs at one setting moved opens by 1-14 (draco at via cost 100: 49); the setting's gap beat that spread on 1 of 6 boards, and an explicit via cost of 50 gave other counts than the "default" (so default is not 50). Learn labels must be per connection and averaged over 3+ repeats (E194).

**Why:** E185's per-board one-run labels looked like signal and were chance; E191 read at 14:50Z found its job had ended before 14:45Z though the read was deferred to 16:10Z.

**How to apply:** at each PLAN run `tools/gpu-run --status` on every job a deferred read waits on and read it early when done. When writing a learn check, look up the baseline's number on each target first (E184: crossing count AUC 0.84 on Aleste) and set the bar as "beats baseline", not a fixed margin above it. See [[plan-per-board-run-label-noise-measure-first]].
