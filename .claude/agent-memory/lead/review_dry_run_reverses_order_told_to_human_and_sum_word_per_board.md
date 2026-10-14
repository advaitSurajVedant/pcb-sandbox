---
name: review-dry-run-reverses-order-told-to-human-and-sum-word-per-board
description: REVIEW of a Referee dry run of a patch apply whose finding reverses what my request told the human (the approval tool itself writes eval/VERSION), beside a builder trial whose word is a sum over boards
metadata:
  type: feedback
---

REVIEW c20261013-161258 (pcb-n0h7 step 3 = dry run of S4; pcb-rk3p step 2 = fr-keepout-v24 trial, word FIXED).

- A finding about the human's tool means: check my own sentences to the human in the same REVIEW. tools/pcb: an open request whose text names eval/VERSION or "evaluator release" is a release request for the HIGHEST eN its text names (if above the one in force); approving it writes eval/VERSION at once and the view says "scores count from now on".
  **Why:** my request said "your part is one word in the version file when the Referee reports the patch applied": wrong twice (the tool writes it at approval; a release commit must hold its own name in the version file, so the apply comes after).
  **How to apply:** in a release request write: nothing to edit by hand; the approval switches the name; until the release record (S4b) and the guards' successors (S6) no number counts although the dashboard says so; a yes by message leaves the file as it is and the apply waits. Correct the request and the [human] line in place with "CORRECTED <clock time>", archive the old sentence. After any edit of a request run `grep -oE '\be[0-9]+\b' <request> | sort | uniq -c`: never name a higher eN, a correction included.
- From the approval until S4b and S6: the tools do not stop a scored run (only the status label and the two tree guards mark it; the hidden-test tool reads neither name). The protection is my orders: no scored run, no publish step, no hidden-test call. Put the rulings on the task with `bd note <id> --file` in the REVIEW itself (see [[plan-no-answer-dead-background-routes-and-dry-run-of-apply]]: they were once owed).
- Work beyond the order that stays in side copies or read-only and is named by the Referee: one Risks item, "none struck". The unordered state was the one that mattered; my expectation (PIN and WINDOW failures) was wrong and I said so.
- A word that is a sum over boards (FIXED: sum C_1B ON >= OFF): give the per-board differences; a board that loses with no treated item on either side is not the rule's effect: write "the switch or the spread between two routes, not separated, one route a side". Give the sum under the other option too (1A: -3), so the word's dependence on the human's choice shows.
- Next trial spec: the route record must store the command and the load (this one stored seconds and exit code only; the load was in router.log as "loadavg before route").
- Mechanics under the $4 step budget: STATUS.md lines run to thousands of characters: outline with awk (line number, length, first 210 characters); do every edit of STATUS.md and the ledger with ONE python script written by the Write tool (assert old text count == 1, placeholders for values the script measures, replaced lines archived to comms/reviews/). Bash refuses heredocs with braces and quotes, `$(...)` with nested quotes, `cd X; git -C ...` (use `git -C <abs>` alone); `rg -oh` prints help (-h): use `-oI`. Take the stamp from the clock (time.strftime), not a guess.

## Index line as it stood until 2026-10-14 (moved from MEMORY.md)
- [REVIEW of a dry run of an apply that reverses what my request told the human; a sum word read per board](review_dry_run_reverses_order_told_to_human_and_sum_word_per_board.md) — the approval tool writes the version file itself
