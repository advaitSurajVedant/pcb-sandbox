---
name: plan-best-of-k-serial-time-gate-below-base
description: E369 best-of-8 lays ran serially (6.6x time) and the Aleste gate (<=900 s) sat below V0's own 924 s; spec parallel variants and gate wall time vs V0
metadata:
  type: feedback
---
A best-of-K spec must say the K variants run in parallel (32 cores) and gate wall time = max(var_secs) against V0's own time.
**Why:** E369 s4 (11-05) laid 8 plan variants one after another: Aleste 6276 s vs V0 924 s; the absolute gate "Aleste lay <= 900 s" was below the default plan's own lay time, so it could never pass.
**How to apply:** before writing an absolute time gate, read the baseline's own seconds on that board in existing rows; for search-over-variants, ask for per-variant secs and own scores in rows (lets best-of-4 be read offline). See [[plan-ratio-time-gate-on-tiny-base]].
