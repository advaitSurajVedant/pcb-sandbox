---
name: review-carried-rows-ruling-sibling-files
description: REVIEW of a Referee ruling that carries stored rows on byte-identical boards (four points left for me to overrule), beside a no-routing prepare step of a routed screen; no version scored
metadata:
  type: feedback
---

REVIEW c20261012-201109 (placement-v6's scoring ruling on pcb-c1ii; pcb-0cxr step 1). About 20 calls, $1.9.

1. A ruling that rests on "the callee gets only file X's bytes" is checked by reading the two or three functions it
   cites, not its argument. Here eval/e2e.py route() calls copy_board(), which also copies PROJECT_EXTS (.kicad_pro,
   .kicad_dru) from beside the placed board, and eval/place_suite.py place() copies the input's project files only
   when the placer has not written them. So the byte-identity check had to hash those files too (my condition A).
   **Why:** the other handoff of the same cycle (the riser screen) changed the router's input through the project
   file alone, the board's bytes equal: the two handoffs read together named the hole.
   **How to apply:** for any "carried rows / unchanged input" ruling, list every file the callee's copy function
   takes and require a hash of each; show on the stored side that the condition moves nothing (hashes only, no row).
   Rule every "FOR THE LEAD TO OVERRULE" point in the same REVIEW ([[review-guard-reading-to-overrule-and-word-outside-my-list]]):
   bead note (must not start with the word that opens the routes), STATUS review line, ledger History line, a plain
   FOR THE HUMAN line. Add the fallback rule for a failed self-check: which rows alone give the word, no choice
   after the data.

2. Recount of a rebuilt router input (DSN) against a stored one: the first line holds the file's own path, so
   sha256 never matches; `diff a b | cut -c1-170 | head` shows it is line 1 only. A class-block parse must be
   quote-aware and mask `(string_quote ")` first. `wc -lc` + diff line ranges were enough to place every changed
   line inside the class blocks.

3. A width set exactly at the board minimum (0.2 = min_track_width = the scorer's floor max(board min, 0.1)) can
   read as a violation by rounding: say it on the bead before the route, do not change the fixed word.

4. Env: in zsh `echo =====` fails ("==== not found") and stops an `&&` chain: print separators as `echo "-----"`.
   Whether the daily token report ran: `rg -l token_report comms/handoffs/lead/<date>-review-*.md`.
