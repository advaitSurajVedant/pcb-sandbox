---
name: review-count-condition-needs-stored-detail-key
description: A "row counts only if detail.X" rule needs X in the readers' DETAIL_KEYS; check before ordering the runs that rule reads
metadata:
  type: feedback
---
A rule of the form "a row counts under release R only with detail.<key> = v" is unreadable if the suite readers drop
that key from stored rows (eval/run_suite.py and eval/e2e.py keep only DETAIL_KEYS). On 2026-10-14 the e8 rule
(neck_check true, track_width_limit 1B) stood for a day before the Referee found both keys missing (Finding B, S6c).

**Why:** metrics.tiers() computes the key, but published rows keep only DETAIL_KEYS; a check from stored rows then
has nothing to read, and a measuring run of hours would have to be redone or the rule waived.

**How to apply:** when I write such a rule, `rg -n "DETAIL_KEYS" eval/` and confirm the key is listed in every
reader; if not, order the append (plumbing, pinned) in the same step that lands before the runs. Related:
[[review-release-needs-reader-code-beyond-approved-patch]].
