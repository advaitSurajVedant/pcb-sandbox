---
name: review-one-board-gain-and-screen-null-from-class-order
description: REVIEW of a line_gain yes that rests on one board, beside a routed screen whose word read null only through T0 false caused by the class-list order of the screen's own project copy (my spec); the recount's vacuous checks, the ruling, the confirm rule
metadata:
  type: feedback
---

REVIEW c20261012-221715: fr-keepout-v23's verdict (YES, rules 1 and 3, both from mearm) and the riser width screen pcb-0cxr step 2
(37 of 37 closed, word SCREEN-NULL by the letter through T0 false).

**Rule 1: a recount with guessed key names passes vacuously.** My first look.py read `T0_integrity` (the key is `T0_integrity_ok`),
so clean was false on every row and "new T0 failure" could never fire, and it still printed word yes. **Why:** a never-a-gain
check that finds no key finds no failure. **How to apply:** print `sorted(row['tiers'])` first, count rows where the key is
missing (assert 0), and compare my own clean (T0_integrity_ok, T1_shorts 0, T2_legal_completion 1.0, T3_drc_errors 0) with the
row's `clean_pass` (0 differences on 174 rows). dev-v1 groups: `scoreboard/noise/e7-dev-v1.json` boards[b].group (7 real, 90
synthetic), not the board name. Add "either row below threshold" beside the rule's "both rows" as my stricter count.

**Rule 2: a screen that edits a project file needs an integrity control before its route.** KiCad's board save (the wrapper's
first save, fr-work/board.kicad_pro to p2-out-0.kicad_pro) writes net classes in name order after Default; eval/integrity.py:31
compares `net_settings` whole, so the class list by position. A class appended out of name order (my spec: "escape02" after
"wide") reads T0 false with 4 diffs and no copper change. **Why:** my step-1 control compared the DSN only; the one condition
that failed was made by my own class name. **How to apply:** in the spec, write classes sorted by name (or name the new class
to sort last) and add a no-routing control: the evaluator's integrity on the prepared input against itself after one
load/save. Check a flag like this with a JSON walk of every project file in the folder (class order per file names the stage).
The same fact binds any fix version that edits the project file.

**Rule 3: the word stands by the letter; the repeat is fixed before its data.** I did not turn NULL into PASS. Ruling on the bead:
word stands, cause named as mine, "the null says nothing against the hypothesis", ONE confirm route whose only change removes
the artifact, the same four conditions on that route alone, a load gate BEFORE the route (load1 below 8, else no route in that
step), NULL final otherwise, no third route. **Why:** a failed deterministic harness condition is not a noisy score, but a
second draw read by a softer rule would be. See [[review-spec-quoted-text-form-became-the-parser]],
[[review-check-replaced-after-score-print-and-patch-for-human-file]].

**Other facts of this REVIEW**
- A yes that rests on one board: keep the word, write the without-that-board recount in the best cell, History and Results
  (the Referee had it; my recount gave the same +.002328 against +.006953).
- W at a gain on a frozen line: 3 gains in 8 counted steps, p = 4 / 12, W 8 (.6667^7 = .059, ^8 = .039); no plateau is read.
- A builder route read load1 19 to 21 with no project job live (0.78 three minutes earlier); cause not found; the code-graph
  rebuild log (~/.cache/graphify-rebuild.log) ended 22:36:18 and load1 was 1.04 at 22:36:57, so one reading against it.
- Ledger row edit that worked first time: `row.split(' | ')` gives 6 cells; prepend the new state to each cell and keep the old
  text behind "Before this REVIEW the cell read:"; History bullet inserted at index 25 (newest first). STATUS: one apply.py
  with index asserts on line starts, the replaced REVIEW line appended verbatim to the status archive.
- Bash refuses awk programs with a pipe inside and `;`-chains ending in `python3 -c "..."`; use a script file.
- Cost: about $2.2 for this REVIEW, 23 calls.
