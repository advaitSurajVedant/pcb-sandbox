---
name: plan-best-near-suite-ceiling
description: PLAN when the active line's block is due but the best pipeline sits near the suite's clean ceiling and the leftover boards have no cause (place-v1, 2026-10-11); the human-placement router.log check, what fr-work keeps, the missing hidden-test path as a Referee measure bead
metadata:
  type: feedback
---

Rule: before aiming a placement step at a board that stays incomplete, put the pin's router.log of that board under the HUMAN placement beside the candidate's (one jq over 4 to 6 named files: fr_final.unrouted, legalize.deleted, legalize.history, reroute.before / .after / rounds / remaining_s). If the delete counts are about equal, the placement is not the cause and no placer step is ordered.

**Why:** PLAN c20261011-023326. STATUS said "1-Wire-Wing and RX5808 stay incomplete on v4's placement" and I was drafting a placer change. The logs: 1-Wire-Wing deleted 34 (human) and 29 (v4), cat-trainer 83 and 84; the reroute loop ended with about 270 s unused on both; the human run just got its last connections closed. That is fr-keepout's reopen question, not a placement target. Cost of the PLAN: $2.1 of 4, 24 calls.

**How to apply:**
- Stored runs on place-v1: runs/eval/place-v1-reference-v21-e6 (human placement), placement-v4-place-v1-p1 (+ -aa2, -aa3), joint-search-v2-place-v1-p1 (+ -rr), grid-place-v1-p1-aa1..3; per board router.log, rows one level up.
- <board>/fr-work/ keeps input.kicad_pcb, board.dsn, board.ses, p2-* rounds: the board before the first legalize pass can be rebuilt without routing. The log has error counts per pass, no types: a builder [measure] bead with the witness "rebuilt error count = legalize.history[0].errors", tried on one named board first.
- Earlier trial tables answer "would setting X do it": runs/builder/placement-v5-motor/suite/suite.tsv (ic-margin 4 per board), and the bead's notes ("no single margin holds all three").
- A line with Gain against the champion but no hidden-test path cannot pass gate 3: that is a Referee [measure] bead (patch as a file under runs/referee/, stand-in test on dev-pool boards, release request; no eval/ edit, no tools/holdout call), not a [human] line repeated in STATUS. A scorer-interface option for the human rides in that request as a no-code paragraph with a default.
- With several ready Referee beads, set the one wanted first in progress (bd update --status in_progress with --append-notes in one call); see [[planning-rules]] (bd claim ignores priority).
- No method-line change = no ledger edit; say so in the handoff. STATUS Next: head -n 54 + part file + cp, then rg "^## " for the heading's line.
