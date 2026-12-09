---
name: plan-check-record-source-coverage
description: A builder's layout-match check compared against a stored column that covered 6 of 35 boards (E608 sha check: 18 of 21 record-clean boards read record None, PENDING forever)
metadata:
  type: feedback
---
Before trusting a "0 DIFF" check, count how many rows have a record value at all.
**Why:** E608 sha_check read layout_sha from runs/e599/rows.jsonl, which held only the 6 boards of the e599 trial; 18 of 21 boards could never become DIFF. The builder reported "0 DIFF, 20 PENDING" as fine.
**How to apply:** in any check bead, require "no row reads record None"; point at a source that covers every board (e599_pipeline_launch.record_layout + moved() for poses). Related: [[plan-launcher-free-not-record-layout]].
