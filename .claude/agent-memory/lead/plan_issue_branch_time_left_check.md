---
name: plan-issue-branch-time-left-check
description: PLAN that issues a method block a pre-fixed opening rule ordered (rip-up search on dev-v2): before the spec, join the reach table with the time the pinned router leaves of the per-board limit; the reach of .0228 fell to .0039 on boards with time for one move. Also the cost shape of a $4 PLAN.
metadata:
  type: feedback
---

Before writing the spec of a search version that runs AFTER the pinned router inside the same per-board time
limit, count per board how much of the limit the pin leaves (stored rows: `runtime_s`) against the loop's minimum
for one move, and put the reach on boards with room into the spec and under the PLAN bullet as a limit.

**Why:** PLAN c20261011-162843. The opening rule's TAKEN branch (pcb-0rb6, reach .02281) ordered joint-search's
block. router/search/loop.py hands the pin the whole budget and needs 135 s for one move (MARGIN_S 25 +
MOVE_MIN_S 90 + VALUE_EST_S 20). In v21's run c1, 13 of the 17 TAKEN boards used 222-264 s of 300; only 4 boards
(ServoPCB, deskbot, ThinkerShield, NunchukRF; 7 TAKEN rows) leave time: reach .0039, no margin by rule 1. A
reach rule I fix on leftover connections should carry "on boards where the mechanism has time" from the start.
The stored row's `candidate_info` holds the pin's whole stage record (reroute rounds and seconds, fallback
batches), so "where does the pin's time go" needs no routing.

**How to apply:**
- edge.py pattern (runs/lead/plan-162843/): corridor summary.json `.boards[b].connections`, corridor.tsv rows by
  class and blocker count, results.jsonl `runtime_s`; print per board + one JSON of reach sums (check: the total
  equals the published reach).
- Block spec shape: one bead for the block, step 1 detailed with ONE flag (default = old behaviour, test that
  fails without it), control before code, a word rule fixed before routing, and what follows each word fixed
  in the bead (so the next PLAN does not decide after the data); later steps as outline.
- A request to the human written before its options are measured: say which numbers are arithmetic, order the
  Referee's stored-row measure of the options in the same PLAN, and let it append a marked note to the request.
  Name the concrete case the picked option lets through.
- Cost: at 90k tokens of context every call is about $0.15, whatever it prints. Read less up front (STATUS Next
  by `sed -n | cut -c1-1500`, not the persisted 35 KB), then write all files in ONE message (specs, request,
  memory, apply.py) and run bd create + apply.py in one Bash call; apply.py takes the new ids from the
  `bd create --json` output files and writes STATUS, ledger, handoff, checklist and the MEMORY.md line.
- STATUS at 60 lines with a new [human] line: the blank line after the title can go.
- TWO TRAPS of that one-call form (cost me a fix.py): a Bash chain with `bd create ... > file` is refused, so the
  script runs bd create itself (subprocess, `--body-file`, `--json`); and the JSON prints the description BEFORE
  the id, so "first pcb- id in the output" is an id quoted in my own spec (I wrote two closed tasks' ids into
  STATUS, ledger and handoff). Match `"id"\s*:\s*"(pcb-[a-z0-9]+)"` and assert the id is not one the spec names.

Related: [[plan-reopen-decided-by-overlay-measure]], [[review-opening-rule-read-and-null-measure]].
