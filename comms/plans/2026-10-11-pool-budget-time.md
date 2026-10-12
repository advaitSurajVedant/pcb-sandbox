[measure] Pool boards that run into the router's 300 s limit: does 540 s close them (placement-v4's stored placements, the pinned router, foreground waves; informational, no line)

ROLE builder. PRIORITY 1. ONE STEP, about 40 calls. No line; counts on none; makes no version; no edit under router/.
Written by the lead at PLAN c20261011-192423.

WHY. Of the 22 pool boards that placement-v4 + the pinned router (fr-keepout v21, f5d8428) leave open, the router
ends by itself with connections left on 12 and runs into its limit on 8 (route a) and 6 (route b) (pcb-uub7:
runs/builder/pool-open-stage/boards.tsv, columns stage_a, stage_b, budget_both); under the human's placement 17 of
the 22 are ROUTER-BOUND (pcb-ypc4). So the room on these boards is the router's. The goal contract's headline is the
clean-pass rate "at 600 s per board (300 s of placement plus 300 s of routing, or 600 s for a search that interleaves
them)", while the end-to-end scorer routes every returned placement for 300 s. Question: is time the lever on the
boards over the limit?

HYPOTHESIS (one). With budget_s 540 in place of 300 (the pin's command, nothing else changed) at least 3 of the 6
boards with budget_both = True end with no open connection.

SETS, fixed before the data, from boards.tsv:
- CORE = the rows with budget_both True (6 expected; write the count; if it is not 6, go on with what the file gives
  and say so).
- EDGE = stage BUDGET in exactly one of the two routes, and open in both.
- CHECK = the first 4 rows by name with FR-STOP in both routes.

RUN. For each board: the placed board that the stored route a used (scripts/pool_v2_route.py and
scripts/pool_ref_route.py show where routes a and b of both sets, pool31 and b6, are stored; write the placed file's
sha256, equal to route a's input), routed by the pin's command from router/candidates/fr-keepout.json at f5d8428
with budget_s = 540 and the seed route a used, then scored by the same functions that gave routes a and b their open
counts, so that the counts compare. Same wave size and CPU set as routes a and b (4 boards at a time).
- Everything in the foreground, nothing in the background. A routing wave lasts about 9.2 minutes: give that Bash
  call timeout 600000 and let the script kill a router still alive at 585 s (row NO-ROUTE, counted as not closed).
  Score a wave in a SEPARATE call.
- Order: wave 1 = 4 CORE boards; wave 2 = the other CORE boards, filled up with EDGE boards; wave 3 = CHECK, only if
  it starts before minute 55 of the step. No wave starts after minute 60.
- Write uptime's load1 at each wave's start into the table. A wave started above load1 8.0 is marked LOADED and its
  boards leave the word's count.
- Before wave 1: a run card in registry/runs/ (registry/SCHEMA.md) with the hypothesis, the sets and the word rule.

TABLE. runs/builder/pool-time/table.tsv, one row per board: board, set (CORE, EDGE, CHECK), placed_sha256, open_a,
open_b, stage_a, stage_b, open_540, stage_540 (BUDGET if the router was still working at its limit, FR-STOP if it
ended by itself, DELETED, NOT OPEN), wall_s, T2_540, drc_errors_540, load1, closed (open_540 = 0 and T2 = 1),
below_band (open_540 < min(open_a, open_b)).

WORD, over the CORE boards that were routed and are not LOADED (n). Fixed here, before any routing:
- TIME-CLOSES: closed on 3 or more.
- TIME-PARTLY: closed on 2 or fewer, and below_band on 4 or more (on all of them, if n is under 6).
- TIME-NO: everything else.
- CUT: fewer than 4 CORE boards have a row (say why).
Also print, without a word: EDGE closed of its n; CHECK rows whose open_540 lies outside the band of open_a and
open_b (expected none: a router that stops by itself should not use more time); how many CORE rows still read BUDGET
at 540 s.
What the lead does with the word is fixed in STATUS.md (Next, PLAN c20261011-192423). Do not act on it.

DONE WHEN. table.tsv, summary.json (sets, n, counts, word) and README.md (10 lines) under runs/builder/pool-time/;
the script under scripts/ with a test of the word function on made-up rows (tests/, pytest through tools/q); the run
card; the bead closed with the word and the counts; the handoff. All numbers are informational: one run per board,
and no suite, bar or floor exists for these boards.

NOT IN THIS STEP. No edit under router/, eval/ or data/; no new version; no hidden-test call; no other time value
than 540; no reading of why a board stays open.
BUDGET. 40 calls, 3 routing waves at most; at minute 60 write the table with what exists.
