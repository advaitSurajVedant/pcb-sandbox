---
name: review-verdict-second-suite-narrow-comparison-and-inherited-defect-word
description: REVIEW of a verdict from stored rows on the suite that decides promotion, beside a comparison whose yes hangs on one board by .0007 and a builder word on an inherited short; done in 14 calls with one check.py and one apply.py
metadata:
  type: feedback
---

A verdict read from stored rows + a comparison that names the put-up version + a builder word: one check.py, one apply.py, about 2 dollars.

**Why:** REVIEW c20261013-080230 had a 4 dollar cap and STATUS.md lines of 1 to 5 thousand characters; three refused shell
calls (a `for ... $s` loop, `cd; awk`, `cat > f <<EOF` before other commands) cost about 0.1 each with nothing done.

**How to apply:**
- check.py (runs/lead/review-082300/check.py, reusable): commit name-status (nothing under eval/, scoreboard files all
  added); tool sha256 against the PLAN's check.json; rules record: tool and cfg hashes, and the stored head hash found
  by hashing line prefixes of the .md; the recount from the run reports' `rows` (rule 1, up/down/same, boards at .10,
  clean-run counts per side, P0/T0/T1 per row); the rise without the top board; one sha256 of placed.kicad_pcb over
  all runs for an "inherited placement" word. The tool's --check through subprocess inside a python heredoc.
- A yes that rests on one board: print that board's per-run values on both sides and the state the search returned.
  Stable in 3 of 3 runs = the method doing its job, say so; the margin and the one board still go under Risks.
- A put-up rule fixed before the data is followed even at a margin of .0007; say what hangs on it now (here only the
  order of section 6 readings, both versions expected to reject on the same short).
- The Best rule (first version scored on the deciding suite = best there, steps without a gain from 0, no gain added)
  applies to every line, not only the one it was first used on: check the other line's cell for its wording.
- apply.py: find every STATUS anchor by line prefix, assert count 1, build all new lines, write nothing until every
  assert passed; keep each replaced text verbatim in the review file; merge "run N of 3, no verdict" Results lines
  into the verdict's one line. Bead note through subprocess (`bd update <id> --append-notes` works).
- A [human] line repeated from an earlier cycle: a cause I had worded from memory (another part's copper) was the
  board's own copper text by the builder's table. Correct it in the same line, in plain words.
- Shell here: no `$var` loops, no `cd; awk`, no leading `cat > file <<EOF`; use Write for files and python heredocs.

Related: [[review-one-board-gain-and-screen-null-from-class-order]], [[verdict-review-recipe]],
[[plan-send-verdict-and-walk-promotion-conditions]]
