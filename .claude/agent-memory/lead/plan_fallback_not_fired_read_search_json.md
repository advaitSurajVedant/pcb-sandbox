---
name: plan-fallback-not-fired-read-search-json
description: E601 LED fallback_fired false x3 = all other candidates "same placement" in search.json; lead can answer such "why didn't it fire" questions itself in 2 reads
metadata:
  type: feedback
---
A "fallback did not fire" question (E601 LED, 12-09) was answered by the lead in 2 reads: the pick's search.json marked
every other candidate "same placement as <returned>", and the launcher's candidates() skips those. Not a bug.

**Why:** the question had been parked as builder step-4 work for two PLANs; one lead read saved a builder step.
**How to apply:** for a "why didn't X run" question on a job's rows, read the per-board log (search.json, info.json)
and the skip condition yourself before writing it into a builder bead.
