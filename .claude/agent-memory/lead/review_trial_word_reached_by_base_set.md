---
name: review-trial-word-reached-by-base-set
description: REVIEW of a search trial whose word was reached by the old move, with the new set shape never run on the target board because of my relative size filter; plus STATUS cut technique and the lead's cost share
metadata:
  type: feedback
---

A trial word must count only moves of the hypothesis' shape, and a set rule must be dry-run on the trial boards' stored state 0 before any routing.

**Why:** pcb-xbj1 step 2 (REVIEW c20261011-172103). My spec's word CLOSES-SMALL was reached on deskbot through joint-search-v1's own base set, which my rule kept as "last set". My size filter ("more copper items than a tenth of the board's items") left out every corridor net on the two small boards: on ServoPCB (under 40 copper items) a net of 4 items was "too big", so the board that was the block's only gain path planned 0 sets of the new shape. Second set-rule fault of mine in one block (step 1: sets nested by copper count put GND in every one, see [[review-trial-inside-pin-range-and-request-prediction]]). The block ended by the pre-fixed rule without the hypothesis being run where it mattered.

**How to apply:**
- In a spec with a set or filter rule: item 0 = the planner alone on each stored state 0 (routes nothing), a table "sets of the new shape planned per board", and a STOP if the target board plans 0. Absolute limits (items), not a share of the board, when boards differ in size by 10x.
- Word rule: "closed by a move of the new shape" (name the excluded base set); a control that repeats the old move is not enough.
- Both rule runs tried the same sets in the same order: a second run of a deterministic set list tests the route move's spread, not more sets. Say so, and count sets tried against sets planned (6 of 15, 2 of 63: time-bound).
- At the REVIEW, read the earlier step's move logs for the same board before writing "never tried": one jq over out.moves.jsonl, sort, uniq -c (15 distinct sets on ServoPCB; count them, I first wrote 7 for 9).
- check.py: a record's value field can be a dict (state0_value.unconnected); 16 "failed" cells were my read. Print one record's field shapes first.
- STATUS from 69 to 60 lines without losing text: join Results continuation lines, merge two reference bullets, remove answered Risks bullets with "git show <commit>:STATUS.md" as pointer, move the human's answer verbatim into the Next reply line. One apply.py with asserts (line starts, count == 1), written once, run once.
- Refused Bash forms this time: awk (needs approval), `$(...)` or `$r` inside a for loop ("simple_expansion"). Passing: `sed -n 'Np' file | rev | cut -c1-N | rev`, `sed -i 's/../../'`, python3 -c with a plain loop, `bd note <id> "text"`.
- Cost report 2026-10-11: lead 56 runs, 2.5M output tokens, the day's largest share (about 45k per run). The fix is shorter STATUS and ledger paragraphs (facts + pointer to check.txt), not a script.
