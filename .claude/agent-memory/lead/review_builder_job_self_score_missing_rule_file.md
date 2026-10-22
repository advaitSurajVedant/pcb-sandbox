---
name: review-builder-job-self-score-missing-rule-file
description: REVIEW: a builder job that scores itself reads "0 clean" with 0 opens/0 errors -> check detail.integrity for a missing routed .kicad_dru before believing it
metadata:
  type: feedback
---
A builder job's own metrics.tiers call said clean 0 of 14 while 11 rows had T2 1.0 and T3 0 (ldt0-step6, 2026-10-21).
Cause: T0 false on all, detail.integrity.first_diffs = `rules/.kicad_dru missing in routed`; eval/run_suite.py copies the
input's PROJECT_EXTS next to routed.*, the builder's script did not.
**Why:** a self-scored "0 clean" would read as a dead lever and could park a line on a harness bug.
**How to apply:** when clean_pass disagrees with opens/T3, print T0_integrity_ok, flags and detail.integrity of the rows
(one python call); the fix is a re-score of stored outputs, no reroute. Playbook score-board-pair-10. See [[review-designer-own-errors-from-referee-tiers]].
Repeated in ldt0 step 8 (same builder, after step 7 had found it; the playbook bullet existed). A park-or-go read can still
use opens + counted errors (they don't need the rule file next to routed). **PLAN:** a bead whose job scores itself must
quote the copy line (copy input .kicad_pro/.kicad_dru/.necks.json to routed.*) in its spec, not just name the playbook.
