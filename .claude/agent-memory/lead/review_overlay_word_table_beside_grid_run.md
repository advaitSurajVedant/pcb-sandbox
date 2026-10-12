---
name: review-overlay-word-table-beside-grid-run
description: REVIEW of a no-routing overlay table whose word (FREE / TAKEN) has a consequence fixed at the PLAN, beside one more grid run of a new suite; what to recount, what goes under Risks, and how to keep STATUS from growing
metadata:
  type: feedback
---

REVIEW c20261012-012935 (pcb-2f59 word TAKEN; pcb-t27j step 2 = place-v2 grid run 2). About $2.3, one check.py, one apply.py.

**Rule 1: recount a class table from the per-item files, not from the table.** The builder's tsv and summary agree with
each other by construction. I rebuilt the classes from the 12 `rows.json` files joined to the source `conn.tsv` by
index and asserted the join itself (same net, source class SAME-RULES), that every TAKEN row names a blocker and no FREE
row does, and that the rows cover every SAME-RULES connection of the boards. Sorted lists (multisets), not sets: one key
appeared twice.
**Why:** an index join that slips by one still gives plausible counts; the net-equality assert is the only thing that sees it.

**Rule 2: a consequence fixed at the PLAN names its own board set; the table's reach is not that set's reach.** The
word's reach (.02347) was over all pool boards; the consequence was "boards where Freerouting stops by itself with time
left". Print the per-board reach carriers (3 boards held two thirds) and write under Risks that the condition's boards
are not counted; the count is the PLAN's, before the block's spec. Also put beside the word what the same move did the
last time it was tried (rg -o the old word in the ledger: CLOSES-SMALL = 1 of 14).
**How to apply:** record the word and the consequence verbatim; add no new consequence at the REVIEW; see
[[plan-screen-before-version-and-nontarget-reach]] and [[review-routed-trial-and-reach-count]].

**Rule 3: STATUS line 5 (method lines) is rewritten compact, not prefixed.** A "REVIEW x: ... Before it: REVIEW y: ..."
chain had grown to 4 kB and is printed at every session start. The session-start print holds the old line: write the
current state of each line once (status, counts, best, what waits) and move the old line to the archive.
**Why:** token report of 2026-10-12: the lead was 123 of 235 (61 runs); its fixed cost is STATUS plus the ledger reads.

Small facts: a run's `tree_record.json` has a `summary` key beside waves 1..9 (the closing call; it has
`post_tree_commit`, no `tree_commit`): filter it out of wave checks. A `for ...; do sed | awk '{print $2}'` Bash line is
refused ("Contains expansion"): write led.py / st.py (line map: number, length, head) at once. A [measure] with no line
counts on no line; the ledger still gets a History line with the word.
