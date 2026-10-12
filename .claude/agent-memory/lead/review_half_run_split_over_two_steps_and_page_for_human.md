---
name: review-half-run-split-over-two-steps-and-page-for-human
description: REVIEW of the first half of a Referee run split over two steps (nothing scored, rulings left for me) beside a builder's data page made for the human
metadata:
  type: feedback
---

REVIEW of a half run: read the Referee's record with ONE script that never prints a score, answer its rulings on the bead, and recount a human-facing page by a route the builder's own check did not use.

**Why:** At c20261012-152639 the Referee routed waves 1 to 6 of a 12-wave run and left two rulings "for the lead to overrule"; its next step reads the bead before wave 7, so an answer only in STATUS would cost it calls. Its second ruling existed because at step 0 I had accepted "tree rule and archives at every wave's pre AND POST" without reading what the post code holds (status fields only). The builder's check file (216 comparisons, 0 mismatches) compared the page with the same files it was built from.

**How to apply:**
- Half run: script = (1) every full pre reading reduced to its pass fields and compared to the first (print one, then only diffs); (2) post readings' status fields; (3) sha256 of the rows file's first N bytes against the half witness (bytes only, no parse). Keep a BAN set of score keys; rows stay unread until the verdict's rules are hashed.
- Rulings left for me: `bd note <id> --file` + STATUS Now + the ledger note, same words. Say what the ruling cannot exclude.
- Before accepting any check "as written": rg the recorder for each named check, per reading. If my acceptance said more than the tool did, write that the correction is mine too.
- Page for the human: recount one suite from a Referee report's per-board fields (not the run summaries the builder used), sum every cell (bins = split = n), and read the numbers I quote to the human from the table, not from the handoff.
- Nothing scored still means: one History line, one note under the line, a FOR THE HUMAN line; no Results row.
- Clock: 15 tool calls took 5 minutes; run `date` before writing a time, never estimate it.
- Bash refused `jq ... $R | cut && jq ...` and `awk; echo; awk; python3`: one program per call, or Write a script. Related: [[review-ledger-surgery]], [[verdict-review-recipe]].
