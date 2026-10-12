---
name: review-threshold-word-trial-and-floor-publish
description: REVIEW of a routed trial whose word is a sum against a threshold (K >= x), beside a Referee publish step of a suite's floor and bar; a side column of the table was wrong
metadata:
  type: feedback
---

Recount EVERY column of a builder's table by the bead's formula, also the ones the spec calls "a column, not in the word".

**Why:** REVIEW c20261012-045431 (pcb-6ejt): the word (NOT-REACHABLE, K .006652) held, but kept_v4 was 0 on every row: the script passed (search_left, open_v4) to the shared kept() instead of (open_v4, open_legal). The builder's tests passed (they test the pure functions on made-up inputs only). The right values changed what I tell the human (the legal human form beats placement-v4's own routes on 5 of 5 routed boards).

**How to apply:**
- At the PLAN: for each formula column give one sign rule or expected value the builder's table step must assert (here: kept_v4 >= kept whenever open_v4 >= search_left). inputs.py can compute it.
- For a word "K >= x": per board print K if the board alone kept the yardstick's own count, K at 0 open, and the open count at which K reaches x. That is the one-board flip list in one line (here only rgb-strip, at 4 open or fewer against the human route's 5). See [[review-class-table-word-one-flip-and-remeasure]].
- A board that reads zero by a rule ("NO-LEGAL-FORM: the placer has no feasible cell") is measured again by running the placer on the stored fixed_legal.json (0.3 s each), not by routing. Say in STATUS what it does not show (our box model has no cell; the scorer's P0 rules may allow one).
- Unmoved-parts check of my own: pcb_ops.dump(reference, suite fixed.json) against dump(legal, suite fixed.json), parts outside V compared on x, y, side, rot0, and the count compared = parts - n_V.
- Publish step recount (floor and bar of a suite): rows files' sha256 against runs[].rows_sha256 in the noise file; se_diff = sqrt(2 * sum of per-board sample variances) / n; "from the run means" = sqrt(2 * var(run means)); the noise file's per-board "spread" is the SAMPLE SD of the 3 T2s, not the range (.020367 against a range of .04). Read the file's se_formula text before comparing.
- Before naming a table's columns in check.py: print its header line (pcb-d3m7's class column is `cls`). Two failed runs cost about $0.2 of a $4 REVIEW.
- apply.py with one() / seg() anchor helpers and --dry first passed at the first run; replaced STATUS lines go to comms/reviews/<date>-status-archive.md. A load.tsv sample comes every 10 minutes, so a 5-minute call often has none inside: the before and after readings carry the load rule.
