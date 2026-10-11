---
name: review-routed-trial-and-reach-count
description: REVIEW of a routed control/treatment trial that comes with a no-routing reach count; recount the reach by the value the mechanism uses, name whose "deleted" a number is, Bash forms refused
metadata:
  type: feedback
---

At the REVIEW of a trial with a reach table, recount the reach myself by the value that governs the mechanism before the
count goes to STATUS; a spec of mine may have defined it too wide.

**Why:** 2026-10-11 (pcb-0suz, see [[plan-routed-trial-for-handoff-reading]]): my spec said "mask margin above the
smallest DSN clearance". The smallest takes in pad-against-pad rules (smd_smd, a quarter of the default), so the builder's
table read 35 of 56 dev-v2 boards. With the smallest untyped clearance (regex `\(clearance ([\d.]+)\)`, the paren closes
right after the number) it was 6 of 56, and the bound on the mean T2 fell from .0393 to .0203. The builder had called its
count an upper bound; the wide definition was mine, and STATUS says so.

**How to apply:**
- PLAN side: define a count by the value the mechanism uses and put the regex in the spec.
- A table column named min_* can hold a file's first value: recount from the files (the column said 190.5, the files'
  smallest was 47.625). The witness that matters (treatment arm at 210 in every DSN) still held.
- Two different "deleted": the row's detail.deleted_copper is the scorer's deleting; legalize.deleted and the per-pass
  counts in router.log are the router's own. Write which one a sentence means; a join on the first says nothing direct
  about the second.
- Margin equal to the clearance is its own class: count it apart and write "not read".
- A pre-fixed rule that reads "anything else" stays that; facts the rule did not weigh go under Next "for the PLAN",
  the decision is the PLAN's.
- A high load reading at a wave's start: compare the directories' file times with the previous wave of the same script
  before repeating the word "foreign".
- Bash forms refused in this session: `for f in $(cat ...)` ("simple_expansion"), awk programs with `$N` joined by `;`
  or a pipe, `echo ====` under zsh. What passes: a python file by Write under runs/lead/<review>/ and one
  `python3 file | cut | head`; `rg -cP` with a backreference for "column 2 equals column 4".
- STATUS from part files: head / sed -n / cat joined by && into runs/lead/<review>/STATUS.new, wc -l, then cp. A ledger
  History line: head -25, the part, tail -n +26, cp (or Read offset 24 limit 3, then one Edit on the newest bullet).

**The second trial (pcb-ll1p, 40 routes on dev-v2, REVIEW c20261011-040046): my three-branch rule could not settle.**
FIX had a clause "no routed board reads HARMS", the trial routed a side class too (equal margin, 4 boards), and REPEAT
said "a second pair of waves on the strict boards". One side-class board (Aleste-520EX) read HARMS, so the branch was
REPEAT, and the repeat as written could never change that clause. I wrote "my rule's defect" in STATUS and left the
choice to the PLAN (repeat plus that board / a fix limited to the strict class, named as a departure from the rule /
no fix).
- PLAN side, when writing FIX / NO FIX / REPEAT: for each FIX clause name the boards that can fail it, and make REPEAT
  re-route exactly those. A side class routed "to see" gets its own sentence in the rule (does it veto, or is it a
  second question?), with the mechanism counter as its test (here: first-pass mask bridges did not change in the equal
  class, so the mechanism was absent there).
- A HARMS on a board whose routes end at the time budget: put beside the word the wall time, the DSN diff against the
  stored run (path line only = same input) and the fresh control's own distance from the stored runs (here 8, more
  than the effect of 7), plus the change in units of the suite mean (-.00008). Then the PLAN can weigh it.
- One script does the recount: runs/lead/review-040046/check.py (words, stored marks, pooled against fresh and
  against stored means, witness over every G DSN file, T3 sums, loads, the branch) writes check.tsv and prints 15
  lines; `cut -f` of check.tsv for the per-board view. With `diff ... | wc -l` for check 0 the trial part cost 4 calls.
- The Referee's request of the same cycle: my note at its end also names how many hidden-test runs the month has
  left and which decisions compete for them (a fix version of the router is one more).

## Index line as of 2026-10-11 11:55 (moved here whole to keep MEMORY.md small)
- [REVIEW of a routed trial with a reach count](review_routed_trial_and_reach_count.md) — recount the reach by the value the mechanism uses (untyped DSN clearance: 6 boards, not 35; the wide definition was my spec's); a min_* column can hold a first value; scorer's deleted_copper vs the router's legalize deleting; equal margin apart; python file by Write (awk $N and for-$(cat) are refused); a FIX / NO FIX / REPEAT rule: REPEAT must re-route the boards that can fail each FIX clause (a side-class HARMS left my rule unable to settle), check.py under runs/lead/review-040046 recounts a trial.tsv
