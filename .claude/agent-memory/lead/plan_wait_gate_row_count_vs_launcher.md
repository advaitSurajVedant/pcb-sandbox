---
name: plan-wait-gate-row-count-vs-launcher
description: Referee wait gate written as "N rows" broke when the launcher writes several rows per board (E599 pick check: 3 searches + 3 routes on some boards); gate by boards covered + bead closed
metadata:
  type: feedback
---
A Referee WAIT gate "pick_check.jsonl has 6 rows" (one per board) was wrong once the builder's launcher ran 3 searches and up to 3 routes per board (E599, 12-08).

**Why:** a count gate fires early or never when rows per board change; the Referee may score a partial file.
**How to apply:** write wait gates as "covers all <boards>, every arm routed as spec'd, builder bead <id> closed" plus a bd dep; re-read the gate when the builder's launcher design lands. See [[plan-referee-bead-block-on-pending-check]].
