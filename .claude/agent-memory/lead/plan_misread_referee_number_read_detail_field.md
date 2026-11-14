---
name: plan-misread-referee-number-read-detail-field
description: I ruled a gate NOT MET from a wrong number (karabas "26" for v70; real 10) — read results.jsonl tiers.detail.unconnected_legal myself before ruling
metadata:
  type: feedback
---
Before ruling a gate from a Referee run, read the opens from runs/eval/<ver>-<tN>/<suite>/results.jsonl
field tiers.detail.unconnected_legal (top-level key is absent → None), not from a note or memory.
**Why:** 11-13 I wrote "karabas t1 = 26, gate NOT MET" on pcb-grj9j and STATUS; real value 10 (= E526 arm).
The builder spent a step (pcb-wnvwl) chasing a disagreement that did not exist; the Referee had to recheck.
**How to apply:** also check plan.json of the Referee job for same-job baseline runs (e14-v70-v69 had v69 t1-3)
before calling a gate unreachable. Related: [[plan-base-gate-on-verdict-word]].
