---
name: plan-ceiling-job-read-errors-column-not-just-opens
description: Reading a ceiling/test job's rows (E077): tabulate opens AND errors per arm; "0 opens" rows can be unclean from designer copper failing our rules; a "keep all but v40's open nets" arm is not an upper bound
metadata:
  type: feedback
---
When a test job's summary says "clean 1 / 1 / 1", tabulate per board opens, shorts, clearance and errors per arm before ruling
(rows.jsonl has no "clean" key). E077: bus arm hit 0 opens on 4 boards, but bobc (54 errors) and clock_cb2 (2) were unclean from
the kept designer copper under our rules, and Horticulture had 228 errors in every arm (pre-existing). The real signal (rules
reject designer copper) only showed in the errors column.

**Why:** the pre-rule counted clean boards only; the near-miss pattern decided the next bet (rules-mismatch diagnose E081).
An arm "designer copper minus the nets v40 left open" removes exactly the hardest nets, so it scored worse than the bus arm
(120-channel 61 vs 0) — don't pre-rule it as an upper bound.

**How to apply:** at a job read, print opens/errors per arm per board first; when designing a ceiling arm, keep the hard nets'
designer copper too (true upper bound = all designer copper, scored under our rules). A deferred read task can block the next
launch task (tcpg blocked by 3iqb): closing the read unblocks it. Related: [[plan-ceiling-job-designer-placements-fail-p0]].
