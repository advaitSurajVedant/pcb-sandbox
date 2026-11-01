---
name: plan-partial-rows-decide-diagnose-early
description: A diagnose job's bar can already be met on its finished rows (E292 87/128: room 5/8, 4 clean boards) → read partial rows at PLAN before gating a read task on "job done"
metadata:
  type: feedback
---
Before gating a read task on a job finishing, count the job's finished rows at PLAN with one jq (group by board, min/max).
E292 (placement spread) at 87/128 rows already met its room bar (best >= 3 fewer opens than e12 kept on 5 of 8 boards; 4
boards clean), so the read moved from "gated ~18:15" to this cycle, and the slot-held main bet (E295 → E296) was not starved.

**Why:** gated read tasks idle the builder while a job holds the slot; a bar that can only go up (best-of, min) is decided
by the rows already done.
**How to apply:** for best-of/min bars, read early with a written rule ("word stands unless full rows cross the line");
ask for a noise check (the job's own route of the baseline placement) beside the stored champion number. Related:
[[plan-k-of-n-bar-decided-early-free-slot]], [[plan-slot-held-no-routing-step-first]].
