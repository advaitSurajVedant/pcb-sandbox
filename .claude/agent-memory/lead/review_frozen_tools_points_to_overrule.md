---
name: review-frozen-tools-points-to-overrule
description: REVIEW of Referee scoring tools built and frozen before any row of the candidate exists, whose note leaves a lettered list of points for the lead to overrule
metadata:
  type: feedback
---

When the Referee freezes verdict tools before any row and lists points "for the lead to overrule", rule every point
at that REVIEW (bead note, STATUS, ledger History line, handoff), and check the tools by my own route.

**Why:** REVIEW c20261012-203724 (pcb-c1ii, the two tools that score placement-v6 the composed way). A point left
open until rows exist becomes a change "after a row"; three of ten points could change a word.

**How to apply:**
- Own cases, not their tests: load the tool by importlib, build made-up folders with my own small builder, call
  `main(argv)` under `contextlib.redirect_stdout`, catch SystemExit. Use other mutations than the tests use (the
  other pass, another stored run). About 150 lines, one `uv run python`, a few seconds beside a live job.
- "No number in the output": pop the one block allowed to carry scores, walk the rest for floats; grep the
  candidate's made-up score too. Stricter than a token list.
- A check with a stored side can be read NOW on the reference's stored folders with hashes only (no pass, no
  placer): it tells whether the shortcut survives (here 0 boards CHANGED by the stored side alone) and settles an
  earlier "not checked by me".
- A point that asks "say if X should mean no word", where X = my own condition has no witness: rule no word
  (one branch + one test + hashes again, before the first pass). Offer the cheap way to get a witness.
- A shared tool's new rule reading against a candidate that already has a stored row under the older tool: carve
  that candidate out by name in the ruling (the older reading stands for it); no tool change needed.
- A reading that is easier than the full-run reading (rule 2 on changed boards only): keep it if it follows from
  the accepted ruling, but order that a yes resting on it alone says so in the report's first lines.
- Bash here refuses: `cd X; cat relative`, a heredoc inside a compound command, `$VAR` expansion, `head; awk`
  chains. Use Read / Write, absolute paths, and `rg -n -o "^.{0,200}" FILE | sed -n 'A,Bp'` for long-line files.
- A find filter that excludes the live job by name must match the eval folder's `@` form (fr-keepout@v23-e7).

Related: [[review-guard-reading-to-overrule-and-word-outside-my-list]], [[verdict-review-recipe]].
