---
name: review-rescore-step-no-tier-read
description: REVIEW of a Referee step that scored stored boards again under a new release with a "no tier is read" rule, beside a builder pool measurement whose reading rule (ROOM) was mine
metadata:
  type: feedback
---

When a scoring-again step runs under "no tier read, nothing published", my recount must keep the same rule: one
python file that reads label fields, file times and hashes only, and never prints a pair's `stored` key.

**Why:** REVIEW c20261011-085353 (pcb-iy84, 834 pairs under e7; pcb-5i8m, 31 pool boards). The pairs files'
`stored` value is a dict (the stored row, with its tiers), not a path: my first check.py crashed on os.path.exists
of it, and printing it would have put e6 and e7 tiers in my context before step 3 fixed its reading. In the same
REVIEW I found that my last REVIEW had equated two sets of 8 boards (ref_p0 yes; not under the place_p0 filter):
equal counts, different sets, seen only when I cross-tabbed the table's two columns.

**How to apply:**
- Referee rows: `out/<label>/table.json` has .head (evaluator, cap) and .rows with exit, not_scored, evaluator,
  cap, sha_ok (3 flags), tiers_s; tier-bearing keys to leave alone: tiers_now, stored, equal_stored, equal_replay,
  other_diffs_vs_stored, and `<label>.stdout.log`. rows_map.json is in plan numbering, not run order: the order of
  suites comes from done.tsv's `started` column (cut -f + sort).
- Own witness that costs seconds: sha256 of every pair's `input` and `routed` file against the pairs file's
  stored_sha256 (1668 files in one call), plus "no stored file newer than the first call's start".
- "No tier read" is the implementer's word; what I can witness is that its call script names no tier field (rg of
  the field names over the script) and that its notes carry none. Write it that way in STATUS.
- A reading rule I fixed on a one-sided measurement (candidate + router, no grid or reference side) only says "not
  at the ceiling". At the REVIEW put what it does not show under Risks, with the counts that bound it (how many
  OPEN rows sit at the router's time limit: T5_runtime_s of 250 s or more; how many have a P0-passing reference).
- Before writing "the N boards are X a, Y b": cross-tab the two columns with a Counter of pairs. See
  [[review-two-measurement-steps]], [[plan-foreground-rescore-after-fresh-job]].
- STATUS at 60 lines with a new Risks bullet: merge Next's done beads into one "DONE in this cycle" line; apply.py
  with startswith asserts and a final `len(L) == 60` passed on the first run. zsh refuses a `=====` separator in
  echo (use `---`).
