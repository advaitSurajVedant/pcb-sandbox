---
name: plan-method-step-after-diagnosis
description: PLAN that turns a builder's diagnosis table into the active line's next method step when the cause is not named (placement-v5 on motor, 2026-10-10); checks that changed the spec, and the cheap way to rewrite a bead's step block
metadata:
  type: feedback
---

Checks for a PLAN that orders a method step from a diagnosis table, each from PLAN c20261010-203648 (pcb-bsz, pcb-cld).

- Before naming a change for a target board: `ls scripts/` filtered by the line's name and `bd search "<board>" --status all`. The line's best may already be aimed at that board (placement-v4 was "v3 plus --spread 2" for motor: .83 to .93).
  **Why:** I was about to order "spread the parts on motor" as a new idea; the candidates file's note and a script named after the board showed it was the last version's whole point.
  **How to apply:** the spec gets a "Known, not to repeat" paragraph with those beads, and the candidate's note (`jq -c 'del(.history)'` of router/candidates/<line>.json) is read at the PLAN.
- Which boards can move the headline: one jq of `select(.tiers.clean_pass != true)` over the best's rows and one over the reference rows (board, T2, T3, open, deleted, wall). Boards not clean on both sides with about equal T3 carry input errors: on them only T2 moves. Say in the spec which tier the target board can move (motor: T2 only).
- Cause not named (static numbers do not separate boards, pcb-spy): the method step's first step is a routed trial table on the one board, not a guessed change. Control = the stored placement routed twice; each variant behind a flag whose default leaves the output byte-identical (two sha256 in the note); pick rule fixed before any routing ("both routings below both controls, mean at least N fewer"); "no winner = no version, bead stays in progress for the lead"; a registration rule with its own clause for boards at T2 = 1 and one re-route before a refusal.
- Read the placer's docstring (20 lines) before writing variants: the variants must be things its method can express (constructive HPWL plus single-part sweeps: a margin, a band, a net weight).
- Rewriting a bead's step block in 3 calls: `bd show <id> --json | jq -r '.[0].description' > runs/lead/x.md` with `rg -n "^STEP|^TIME RULE"` in the same call; Write the new block (and a new line 1 if it states the step count) as part files; one Bash of `cat` / `sed -n 'A,Bp'` appends, `bd update --body-file`, and the `bd create --body-file` of the other task. Check the kept line count by arithmetic.
- Cost of this PLAN: about $2.2 of 4 in 20 calls. program.md lines 45 to 175 are 8k tokens (needed once); the cn0-style table's rows for one board answer more than another static script would.
- The exploring line's share: count its last block's steps (4 here) before giving it priority; a bead that waits for a noise file is not its block's turn.
