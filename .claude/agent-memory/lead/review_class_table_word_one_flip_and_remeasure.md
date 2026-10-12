---
name: review-class-table-word-one-flip-and-remeasure
description: REVIEW of a builder class table whose word (REACHABLE / UNSETTLED / NOT-REACHABLE) comes from per-board classes, beside a whole grid run; how to pick the boards to measure again and three check.py traps
metadata:
  type: feedback
---

REVIEW c20261012-034952 (pcb-d3m7 word UNSETTLED; pcb-t27j step 4, place-v2 grid run 3 whole). Cost about $2.6 of $4.

**Rule 1: for a word made from per-board classes, enumerate every single-board class change and list the ones that change the word.** Ten lines in check.py (`word({**mine, board: alt})`). It gives the sentence the human needs ("one board from REACHABLE, no single change gives NOT-REACHABLE") and it names the boards worth measuring again.
**Why:** recomputing class and word from the table only proves arithmetic; the word here turned on 2 UNREAD boards (OpenHardwareExG, Mini-Ultra), and those are the two I ran again, not 2 arbitrary ones.
**How to apply:** measure again = `uv run python` with `from eval import drc, metrics, placement` on the stored boards (the lead may run the scorer's checks read-only; 2 boards of 382 and 67 connections took under 2 min), with my own reading of the raw result (violating parts, unconnected nets by a non-greedy regex), compared cell by cell with the table. Also say where a class rests on 1 or 2 items (n_G 1 or 2 on 4 of 16 boards) and where the share cannot separate (most free parts in a violation: c near 1).

**Rule 2: before a check on parallel builder code, read how the shared folder is used.** The builder ran 3 threads with one `workdir`; `eval/placement.py` `check()` makes its own `TemporaryDirectory(dir=workdir)` per call (and `eval/drc.py` its own), so no cross-board mix-up. One rg on "workdir|TemporaryDirectory" answered it.

**Three traps in my own check.py (3 extra calls):**
- "eval at the tree equals the release commit" by `git diff --quiet <release> <tree> -- eval` FAILS on `eval/RELEASES` (its line is committed after the release commit). Use `--name-only` and allow only eval/RELEASES and eval/VERSION, as the Referee's same_eval_tree does.
- place-suite `rows.jsonl` fields: `board`, `P0_ok`, `tiers.T2_legal_completion`, `tiers.clean_pass` (a P0 failure has T2 0). The scoreboard report json has flat `T2`, `clean`, `P0` per row and `tree.commit` is a LIST. I guessed `T2` and got mean 0.0: rg [[review-wrapper-and-place-rows]] for field names before writing the script.
- An `a and b and c.startswith(...)` chain hid an AttributeError until `a` became true on the second run: compute each operand on its own line first.

**Counts:** a [measure] with no line moves no count on any line (precedent: pcb-lx9l, pcb-msfx); no History line (no gain, gate, park), one Notes line under the line whose target it reads. The replaced STATUS line 6 and the newest FOR THE HUMAN risk line go to the reviews archive file with a heading.

**Token report 2026-10-12:** the lead is the largest role ($120 of $226 list estimate, 59 runs): STATUS is 61 KB in 55 lines. With spare budget, move the e5 and e6 Results lines (informational since VERSION = e7) to the archive rather than adding lines.
