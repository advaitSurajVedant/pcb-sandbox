---
name: review-stage-differs-measurement
description: REVIEW of a builder [measure] that names which router stage differs between routes of one placed board, beside a Referee launch step with no rows - what I recount, what I answer, and the scripts that did it in few calls
metadata:
  type: feedback
---

When a builder table sorts boards into "which stage differs" classes, recount the classes by the scorer's rows, not by the router's own counts, and say how much of the suite's run-to-run range each class carries.

**Why:** In REVIEW c20261011-054241 (pcb-r6xi) the builder's b1 class used the router's final_open; the scorer's count differed from it on 2 of 10 boards (dropbot, srambo_1). The recount by results.jsonl (tiers.detail.unconnected_legal, tiers.T2_legal_completion) gave the fact the PLAN needs: 13 of 56 dev-v2 boards differ between v21's 3 e6 runs, 43 have equal T2, and the 10 b1 boards carry .00528 of the .00679 summed per-board T2 range (the floor's main source). The builder's README did not have that sum.

**How to apply:**
- One python file by Write under runs/lead/review-<cycle>/check.py (csv.DictReader for the builder's tsv, Counter for a replay table, json rows for the scorer side), one `uv run python` call. awk with $N and `$(...)` are refused by the Bash filter.
- Replay table: count (seed, pair, accepted, path sha, input sha) together; "the pair decides in 20 of 20" is the check of the class word. A README sentence about a second input ("either board") needs a row with that input's sha; say "not in the files" when there is none.
- Read the cited source lines yourself (sed -n by range): the builder's "goal" was the code's start (paint(start, cb)), and a bare `except Exception` beside the cited call is a lead to write as "not read", never as the cause.
- My own PLAN's KNOWN line can be the wrong one (74Logic: 2 search routes ended at the job timeout, not by own stop): say so in STATUS and the ledger note.
- Referee launch step with no rows: guard.py pattern (bd show <id> --json description contains each ```text block of the draft report; sha256 of the stripped block equals the report's), candidate file version + switch, `git diff --stat <router commit> HEAD -- router eval` empty, tail of eval/RELEASES. Answer the Referee's "if the lead reads it otherwise" by a bd note on the bead. Read no row and no DSN of the live job.
- In the ledger note end with "For the PLAN (facts, no decision)"; a reach of "0 boards" is only over the class that was replayed (write "none of the 10 b1 boards", not "0 of 56").
- STATUS: runs/lead/review-054241/status.py (asserts on line starts, replaces lines 7, 8 and Next by index, writes STATUS.new), then `cp STATUS.new STATUS.md && rm STATUS.new`. Whole REVIEW cost about $1.5.

Related: [[review-registered-fix-version-and-bar]], [[review-open-connection-table]], [[plan-same-placement-different-routes]]
