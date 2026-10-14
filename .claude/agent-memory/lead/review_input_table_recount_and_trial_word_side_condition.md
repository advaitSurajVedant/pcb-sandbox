---
name: review-input-table-recount-and-trial-word-side-condition
description: REVIEW of a Referee's no-routing table with controls (what an option would change, per suite) beside a builder's routed trial whose fixed word failed only on a side condition my spec worded badly; how the counts reach the human while their question waits
metadata:
  type: feedback
---

REVIEW c20261013-112236: the width limit table of the four suites (which boards' rule files option 4C changes) and
two riser routes with words fixed at an earlier PLAN; the human's question on the same option was still open.

A word fixed before a route stays as its text reads, even when the builder shows the failed clause was stricter than
my intent ("every listed net at one width" fails on nets that got no track). I say whose miss it is, state the fact
the clause was meant to test (no net with two widths, none under the designer's), and apply the consequence the word
names. No re-reading after the data.

**Why:** a word I re-read once the numbers are in is no longer fixed; the facts beside it carry everything the
re-read would have said, and the human gets both routes' counts anyway.

**How to apply:**
- Spec wording: a per-net side condition names its base ("every listed net WITH A TRACK"); nets the router leaves
  without copper have no width, no clearance, no length.
- Recount of a table tool: exec the parser functions of my earlier check script (split its text at the first
  top-level statement), recount the suites the tool's own control does NOT cover, and compare board by board with
  the tool's boards.tsv (tuple of counts), not only totals. Say which suites I did not recount.
- A count that refines a cost I wrote into a carried [human] question ("everything is routed again, 25 h" against
  142 of 222 boards unchanged): do not edit the question; insert a [human] NEW FACTS line before it ("No answer
  needed beyond question N"), say the earlier number is an upper limit and what is still undecided.
- "Changes" has directions: split boards into raise / lower-only before telling the human; a minimum rule needs only
  the raises, the lowering is the gain side (and a routed trial shows what it is worth).
- A trial on listed nets is not a preview of the option (the other nets kept the old width): write that beside it.
- Env: a Bash heredoc that holds braces and quotes is refused ("expansion obfuscation"): Write the script, then
  run it. runs/lead/review-120100/apply.py (--dry) = RFC note + ledger line + 4 STATUS edits + record, idempotent.
- Cost: about $2 in 16 calls.

Related: [[review-release-request]], [[plan-no-answer-runs-superseded-by-likely-answer-no-regret-step-and-runs-rule]].

## Index line as it stood until 2026-10-14 (moved from MEMORY.md)
- [REVIEW of a no-routing table with controls beside a routed trial whose word failed on my clause](review_input_table_recount_and_trial_word_side_condition.md)
