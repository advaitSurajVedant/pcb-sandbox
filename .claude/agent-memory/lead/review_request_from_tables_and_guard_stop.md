---
name: review-request-from-tables-and-guard-stop
description: REVIEW of a Referee request written from a builder's tables, beside a builder step its load guard stopped before any route - the recount, two correct sentences I nearly called wrong, the load witnesses, and the STATUS / lead-note apply form
metadata:
  type: feedback
---

When a request's numbers come from a builder's tables, recount them from those tables (not from the Referee's
counts file), and before calling a sentence wrong, print the values behind my own count and read the rule's lines.

**Why:** REVIEW c20261011-114252 (pcb-9a43, the second placement suite request; pcb-i2xa step 1). Every number
agreed in the end, but my first pass disagreed twice and both times I was the one who was wrong: (a) "8 of the 16
open boards ran to the pin's time limit": my threshold T5 >= 270 s counted 0; the pin's stop shows at 253 to 266 s
(sorted values printed: 8 of 16 there, 7 of the grid's 23 at 256 or more). (b) "rule 1 needs +.005": STATUS says
"+.01" for dev-v2, but program.md lines 97-102 say the larger of the floor and min(.01, a quarter of what is left
to 1.0), so near a ceiling it is the floor .005. A class stated on another base read wrong at first too ("the 6
boards the screen's router left incomplete" = place_v1_filter "T2 below 1" over the 31 routed boards, 5 of them
with ref_p0 yes today): count by the column the sentence names.

**How to apply:**
- runs/lead/review-114252/check.py + check2.py (uv run python): pool-v2-cands/table.tsv (kept_A, kept_B, ref_p0,
  in_dev, author_in_dev, grid_pack_status, place_v1_filter, placement_types as JSON) joined with pool-v2-grid/table.tsv
  (class_*, T2_*, T5_*, aa_moved) and pool-v2-route/table.tsv; newest mtime per earlier folder as the "kept their
  bytes" witness; today's load.tsv rows with load1 >= 2. Write the script with the Write tool: a Bash heredoc that
  holds quotes and braces is refused ("Contains brace with quote character").
- A step its load guard stopped is the spec working: no step counted, bead stays in progress, the request says
  "not run". Load with no job live, four witnesses: the builder's README readings, load.tsv's row and its per-CPU
  cells, my session-start uptime (5-minute figure far above the 1-minute one = a burst just ended), `ls -lt
  runs/logs` (tools/q logs by start time against the reading's time). It goes under Risks, Load, as FOR THE HUMAN
  with what it cost and which launch it threatens; I cannot list processes.
- Lead note at the request's end (5 items): the recount and what I did not recount; what is still unknown; what
  each letter does to the method lines (program.md's sentence; gate counts do not restart by my reading); a lean
  I can name; my default under a bare "accepted" and what I order until a letter. Then a bd note on the tracking
  bead; the [human] line in Next starts "ONE LETTER WANTED".
- No version scored = the ledger is not edited (no History line). STATUS in one apply.py: delete the old PLAN
  paragraph (its orders are under Next), which frees the line for one new Risks bullet (60 stays 60); Next's
  lines by guarded swap of the head only (old head -> new head keeps the tail). About $1.8 of $4 in 17 calls.
- `git status --short` inside the sandbox lists .bashrc, .gitconfig, .claude/commands and the like as untracked:
  mount stubs of the sandbox, not files of the cycle.
- See [[review-composed-bar-and-two-sided-reading]], [[review-release-request]], [[load-beside-verdict-job]].
