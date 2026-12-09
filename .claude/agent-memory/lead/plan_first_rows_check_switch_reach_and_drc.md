---
name: plan-first-rows-check-switch-reach-and-drc
description: Read a running job's first rows for "switch reached the tool" and "DRC on record-clean boards" before the read (E604 12-09)
metadata:
  type: feedback
---
When a price/setting job's first rows land, check two things at once, while it still runs: (1) a field showing the
setting reached the tool (E604 rows: via_costs_in_log [] on all four c50 rows) and (2) error counts on boards the record
holds clean (E604 c50: DRC 335/96/0/8 where v74 is clean).
**Why:** either one makes the whole job void by rule; finding it after exit wastes the read step and a re-launch slot.
**How to apply:** give the builder an offline step during the job: DRC by type ours v stored board, and the argv/env line
where the setting enters; pre-write the VOID rule (e.g. c100 rows identical to c50 = COST VOID). Extend budget +2 once.
Related: [[plan-own-pick-check-needs-stored-argv]], [[plan-zero-opens-with-short-not-clean]].
